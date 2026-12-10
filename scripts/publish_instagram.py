#!/usr/bin/env python3
"""Publica um carrossel (pasta com slide-XX.png e post.json) no Instagram.

Usa a API do Instagram com o token do Login do Facebook para Empresas
(token de usuário do sistema, começa com EAA, não expira). Esse token vale em
graph.facebook.com. Para um token do Login do Instagram (começa com IGAA),
defina GRAPH_HOST=https://graph.instagram.com.

Uso:
    python scripts/publish_instagram.py posts/AAAA-MM-DD-HHMM --dry-run
    python scripts/publish_instagram.py posts/AAAA-MM-DD-HHMM

Variáveis de ambiente (nunca grave no repositório):
    IG_USER_ID        ID da conta profissional do Instagram
    IG_ACCESS_TOKEN   token de acesso de longa duração
    PUBLIC_BASE_URL   URL pública da raiz do repositório de arquivos,
                      ex.: https://raw.githubusercontent.com/ORG/REPO/main
    GRAPH_VERSION     opcional; padrão v23.0 (confirme a versão atual na documentação)
    GRAPH_HOST        opcional; padrão https://graph.facebook.com

Se existir um arquivo PAUSE na raiz do repositório, nada é publicado.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HOST = os.environ.get("GRAPH_HOST", "https://graph.facebook.com").rstrip("/")
VERSION = os.environ.get("GRAPH_VERSION", "v23.0")
DRY = "--dry-run" in sys.argv

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def call(method, path, params):
    url = f"{HOST}/{VERSION}/{path}"
    query = urllib.parse.urlencode(params)
    if DRY:
        shown = {k: v for k, v in params.items() if k != "access_token"}
        print(f"[dry-run] {method} {url} {json.dumps(shown, ensure_ascii=False)}")
        return {"id": "dry-run-id", "status_code": "FINISHED"}
    if method == "GET":
        req = urllib.request.Request(f"{url}?{query}")
    else:
        req = urllib.request.Request(url, data=query.encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as err:
        sys.exit(f"Erro da API ({err.code}): {err.read().decode(errors='replace')}")


def wait_ready(container_id, token, tries=12):
    for _ in range(tries):
        info = call("GET", container_id, {"fields": "status_code", "access_token": token})
        status = info.get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            sys.exit(f"Container {container_id} falhou com status {status}.")
        time.sleep(5)
    sys.exit(f"Container {container_id} não ficou pronto a tempo.")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit("Uso: python scripts/publish_instagram.py <pasta-do-post> [--dry-run]")
    if Path("PAUSE").exists():
        sys.exit("Arquivo PAUSE encontrado na raiz do repositório: publicação pausada.")

    folder = Path(args[0])
    post = json.loads((folder / "post.json").read_text(encoding="utf-8"))
    slides = sorted(folder.glob("slide-*.png"))
    if not 2 <= len(slides) <= 10:
        sys.exit(f"O carrossel precisa de 2 a 10 imagens; encontrei {len(slides)}.")

    user = os.environ.get("IG_USER_ID", "dry-user" if DRY else "")
    token = os.environ.get("IG_ACCESS_TOKEN", "dry-token" if DRY else "")
    base = os.environ.get("PUBLIC_BASE_URL", "https://example.invalid/repo/main" if DRY else "").rstrip("/")
    if not (user and token and base):
        sys.exit("Defina IG_USER_ID, IG_ACCESS_TOKEN e PUBLIC_BASE_URL.")

    child_ids = []
    for img in slides:
        image_url = f"{base}/{folder.as_posix()}/{img.name}"
        item = call("POST", f"{user}/media", {
            "image_url": image_url,
            "is_carousel_item": "true",
            "access_token": token,
        })
        wait_ready(item["id"], token)
        child_ids.append(item["id"])

    container = call("POST", f"{user}/media", {
        "media_type": "CAROUSEL",
        "children": ",".join(child_ids),
        "caption": post["caption"],
        "access_token": token,
    })
    wait_ready(container["id"], token)

    published = call("POST", f"{user}/media_publish", {
        "creation_id": container["id"],
        "access_token": token,
    })
    status = "dry-run" if DRY else "published"
    print(json.dumps({"status": status, "media_id": published["id"], "slides": len(slides)}))


if __name__ == "__main__":
    main()
