"""Komponent Powiadomienia (diagram 11): klasa PowiadomieniaEmail realizuje IPowiadomienia."""
from .interfejsy import IPowiadomienia
from .model import zegar
from .slad import operacja


class PowiadomieniaEmail(IPowiadomienia):
    def __init__(self, adresNadawcy: str):
        self.adresNadawcy = adresNadawcy
        # shortcut: zamiast serwera poczty (SMTP na diagramie 12) wiadomości trafiają do skrzynki w aplikacji (decyzja C3)
        self.skrzynka: list[dict] = []

    def __str__(self):
        return 'PowiadomieniaEmail'

    @operacja
    def wyslij(self, adres: str, tresc: str) -> None:
        self.skrzynka.append({'data': zegar.dzis().isoformat(), 'od': self.adresNadawcy, 'do': adres, 'tresc': tresc})
