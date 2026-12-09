class Style:
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    RESET = "\033[0m"


def handle_print_text(text: str, is_error: bool = False) -> None:
    if text is None:
        print(f"{Style.RED}{Style.BOLD}ERRO: Texto nulo recebido.{Style.RESET}")
        return

    if is_error:
        print(f"{Style.RED}{Style.BOLD}[ERROR] {text}{Style.RESET}")
    else:
        print(f"{Style.GREEN}{Style.BOLD}[INFO] {text}{Style.RESET}")
