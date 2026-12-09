from search import search_prompt
from handle_print_text import handle_print_text


def main():

    user_input = input("Digite sua pergunta: ")

    chain = search_prompt(question=user_input)

    if not chain:
        handle_print_text(
            "Não foi possível iniciar o chat. Verifique os erros de inicialização.",
            True,
        )
        return

    handle_print_text(chain)


if __name__ == "__main__":
    main()
