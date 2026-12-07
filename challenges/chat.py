from search import search_prompt
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

console = Console()


def main():
    # get the user's input
    user_input = input("Faça sua pergunta: ")

    chain = search_prompt(user_input)

    print_markdown_response(chain)

    # print(f"Resposta do chat: {chain}")

    # print(f"Resposta do chat: {print_markdown_response(chain)}")

    # if not chain:
    #     print("Não foi possível iniciar o chat. Verifique os erros de inicialização.")
    #     return

    pass


def print_markdown_response(response):
    """
    Função para imprimir a resposta do chat em formato Markdown.
    Se a resposta for None, imprime uma mensagem de erro.
    """
    if response is None:
        console.print(
            Panel(
                "[bold red]Erro ao conectar ao banco de dados. Tente novamente mais tarde.[/bold red]"
            )
        )
        return

    # Uma única linha: pega o 'text' de cada item se for lista, ou usa direto se já for string
    text = (
        "".join(
            item["text"] if isinstance(item, dict) else str(item) for item in response
        )
        if isinstance(response, list)
        else str(response)
    )

    # Renders Markdown (**bold**, lists, code) inside a clean bordered box
    console.print(
        Panel(
            Markdown(text.strip()),
            title="[bold cyan]Resposta[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        )
    )

    # # Cria um objeto Markdown com a resposta
    # md = Markdown(text)

    # # Imprime o Markdown no console
    # console.print(md)


if __name__ == "__main__":
    main()
