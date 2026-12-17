"""Coleta números agregados da conta via API do GitHub -> data/stats.json.

Conta os commits do autor em TODOS os repositórios a que o token tem
acesso (privados inclusive) e em TODAS as branches, porque o calendário
oficial do GitHub só conta a branch padrão.

O arquivo gerado é público (vai para o repositório do perfil), então ele
guarda só agregados: contagem por dia, por hora, por dia da semana,
totais e bytes por linguagem. Nenhum nome de repositório sai daqui.

Uso:  PROFILE_TOKEN=<token> python scripts/collect.py
Sem token, o script avisa e mantém o stats.json anterior.
"""

from __future__ import annotations

import json
import logging
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

API = "https://api.github.com"
LOCAL_TZ = timezone(timedelta(hours=-3))  # Brasil (sem horário de verão)
WINDOW_DAYS = 371  # 53 semanas, como o calendário do GitHub
OUT = Path(__file__).resolve().parent.parent / "data" / "stats.json"
TIMEOUT_S = 30

log = logging.getLogger("collect")


class GitHub:
    def __init__(self, token: str) -> None:
        self._headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "profile-svg-builder",
        }
        self.calls = 0

    def _request(self, url: str) -> tuple[object, str | None]:
        req = urllib.request.Request(url, headers=self._headers)
        self.calls += 1
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
            body = json.loads(resp.read().decode("utf-8") or "null")
            return body, _next_link(resp.headers.get("Link"))

    def get(self, path: str) -> object:
        body, _ = self._request(f"{API}{path}")
        return body

    def paged(self, path: str) -> list:
        """Segue o cabeçalho Link. Repositório vazio (409) ou sem acesso
        (404/451) devolvem o que já veio em vez de derrubar a coleta."""
        url: str | None = f"{API}{path}"
        items: list = []
        while url:
            try:
                body, url = self._request(url)
            except urllib.error.HTTPError as err:
                if err.code in (404, 409, 451):
                    return items
                raise
            items.extend(body if isinstance(body, list) else [])
        return items


def _next_link(header: str | None) -> str | None:
    if not header:
        return None
    for part in header.split(","):
        url, _, rel = part.partition(";")
        if 'rel="next"' in rel:
            return url.strip()[1:-1]
    return None


def _parse_iso(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


def commit_times(gh: GitHub, repo: dict, login: str, since: datetime) -> dict[str, datetime]:
    """sha -> data local de cada commit do autor, somando todas as branches."""
    full = repo["full_name"]
    since_q = since.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    found: dict[str, datetime] = {}
    for branch in gh.paged(f"/repos/{full}/branches?per_page=100"):
        sha = urllib.parse.quote(branch["name"], safe="")
        query = f"sha={sha}&author={login}&since={since_q}&per_page=100"
        for item in gh.paged(f"/repos/{full}/commits?{query}"):
            if item["sha"] in found:
                continue
            stamp = _parse_iso(item["commit"]["author"]["date"])
            found[item["sha"]] = stamp.astimezone(LOCAL_TZ)
    return found


def collect(token: str) -> dict:
    gh = GitHub(token)
    user = gh.get("/user")
    login = user["login"]
    now = datetime.now(LOCAL_TZ)
    start = now - timedelta(days=WINDOW_DAYS)
    since = start.replace(hour=0, minute=0, second=0, microsecond=0)

    affiliation = "owner,collaborator,organization_member"
    repos = gh.paged(f"/user/repos?affiliation={affiliation}&per_page=100")
    owned = [r for r in repos if r["owner"]["login"] == login and not r["fork"]]
    log.info("%d repositórios visíveis, %d próprios", len(repos), len(owned))

    languages: Counter[str] = Counter()
    for repo in owned:
        languages.update(gh.get(f"/repos/{repo['full_name']}/languages") or {})

    stamps: list[datetime] = []
    repos_with_commits = 0
    active_30d = 0
    cutoff_30d = now - timedelta(days=30)
    for repo in repos:
        if not repo.get("pushed_at") or _parse_iso(repo["pushed_at"]) < since:
            continue
        times = list(commit_times(gh, repo, login, since).values())
        if times:
            repos_with_commits += 1
            active_30d += any(t >= cutoff_30d for t in times)
        stamps.extend(times)

    daily = Counter(t.date().isoformat() for t in stamps)
    hours = Counter(t.hour for t in stamps)
    weekdays = Counter(t.weekday() for t in stamps)  # 0 = segunda
    log.info("%d commits em %d repositórios (%d chamadas à API)",
             len(stamps), repos_with_commits, gh.calls)

    return {
        "generated_at": now.isoformat(timespec="seconds"),
        "since": since.date().isoformat(),
        "until": now.date().isoformat(),
        "name": user.get("name") or login,
        "commits_total": len(stamps),
        "daily": dict(sorted(daily.items())),
        "hours": [hours.get(h, 0) for h in range(24)],
        "weekdays": [weekdays.get(d, 0) for d in range(7)],
        "repos_total": len(owned),
        "repos_with_commits": repos_with_commits,
        "repos_active_30d": active_30d,
        "languages": dict(languages.most_common()),
        "primary_languages": primary_languages(owned),
    }


def primary_languages(owned: list[dict]) -> dict[str, int]:
    """Quantos repositórios têm cada linguagem como principal. Por bytes, CSS
    e HTML de bibliotecas incham a conta; por repositório, o retrato é fiel."""
    counts = Counter(r["language"] for r in owned if r.get("language"))
    return dict(counts.most_common())


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    token = os.environ.get("PROFILE_TOKEN", "").strip()
    if not token:
        log.warning("PROFILE_TOKEN ausente: mantendo %s como está.", OUT.name)
        return 0
    try:
        stats = collect(token)
    except urllib.error.HTTPError as err:
        log.error("API do GitHub respondeu %s em %s", err.code, err.url)
        return 1
    except urllib.error.URLError as err:
        log.error("Falha de rede ao falar com a API do GitHub: %s", err.reason)
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(stats, ensure_ascii=False, indent=1)
    OUT.write_text(payload + "\n", encoding="utf-8")
    log.info("gravado %s", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
