import os
import requests
from dotenv import load_dotenv
from ai_code_validator.crew import AiCodeValidatorCrew

load_dotenv()

GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]
GITHUB_REPO  = os.environ["GITHUB_REPO"]

HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
}

# Extensões relevantes para análise de código C#
EXTENSOES_RELEVANTES = {'.cs', '.csproj', '.sln', '.json', '.yaml', '.yml', '.xml', '.md'}

# Pastas para ignorar
PASTAS_IGNORADAS = {'.vs', '.vscode', 'bin', 'obj', 'TestResults'}


def filtrar_diff(diff_raw: str) -> str:
    """Remove arquivos irrelevantes do diff (metadados do VS, binários, etc)"""
    linhas = diff_raw.splitlines()
    resultado = []
    incluir = False

    for linha in linhas:
        if linha.startswith("diff --git"):
            # Extrai o nome do arquivo
            partes = linha.split(" b/")
            caminho = partes[-1] if len(partes) > 1 else ""
            
            # Verifica se deve incluir
            pasta_ignorada = any(p in caminho for p in PASTAS_IGNORADAS)
            ext = "." + caminho.split(".")[-1] if "." in caminho else ""
            incluir = not pasta_ignorada and ext in EXTENSOES_RELEVANTES

        if incluir:
            resultado.append(linha)

    return "\n".join(resultado)


def buscar_dados_pr(pr_number: int) -> dict:
    base = f"https://api.github.com/repos/{GITHUB_REPO}"

    pr = requests.get(f"{base}/pulls/{pr_number}", headers=HEADERS).json()

    diff_resp = requests.get(
        f"{base}/pulls/{pr_number}",
        headers={**HEADERS, "Accept": "application/vnd.github.v3.diff"},
    )

    diff_filtrado = filtrar_diff(diff_resp.text)

    print(f"Diff bruto   : {len(diff_resp.text)} chars")
    print(f"Diff filtrado: {len(diff_filtrado)} chars")

    return {
        "pr_number":      str(pr_number),
        "repo":           GITHUB_REPO,
        "pr_title":       pr.get("title", ""),
        "pr_description": pr.get("body") or "Sem descrição.",
        "pr_diff":        diff_filtrado[:12000],
    }


def postar_comentario(pr_number: int, comentario: str) -> None:
    url = f"https://api.github.com/repos/{GITHUB_REPO}/issues/{pr_number}/comments"
    resp = requests.post(url, headers=HEADERS, json={"body": comentario})
    if resp.status_code == 201:
        print(f"\n[OK] Comentário postado no PR #{pr_number}")
    else:
        print(f"\n[ERRO] Falha ao postar comentário: {resp.status_code} {resp.text}")


def run(pr_number: int) -> None:
    print(f"\n=== Iniciando análise do PR #{pr_number} ===\n")

    inputs = buscar_dados_pr(pr_number)

    print(f"Título : {inputs['pr_title']}")
    print(f"Repo   : {inputs['repo']}")
    print(f"Diff   : {len(inputs['pr_diff'])} caracteres\n")

    resultado = AiCodeValidatorCrew().crew().kickoff(inputs=inputs)

    comentario = resultado.raw
    print("\n=== Comentário gerado ===")
    print(comentario)

    postar = input("\nDeseja postar este comentário no PR? (s/n): ")
    if postar.lower() == "s":
        postar_comentario(pr_number, comentario)


if __name__ == "__main__":
    import sys
    pr_num = int(sys.argv[1]) if len(sys.argv) > 1 else int(input("Número do PR: "))
    run(pr_num)