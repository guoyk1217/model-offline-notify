from backend.parser.rule_parser import BailianParser, DoubaoParser

def get_parser(platform_name: str):
    if platform_name == '百炼':
        return BailianParser()
    elif platform_name == '豆包':
        return DoubaoParser()
    else:
        raise ValueError(f"Unknown platform for parsing: {platform_name}")
