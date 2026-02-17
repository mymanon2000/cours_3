#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import sys
from typing import Any, Dict

import requests


API_URL = "https://api.whatdoestrumpthink.com/api/v1/quotes/personalized"


def fetch_personalized_quote(query: str, timeout_s: int = 10) -> Dict[str, Any]:
    """
    Appelle l'API WhatDoesTrumpThink et retourne le JSON sous forme de dict.
    Endpoint: GET /api/v1/quotes/personalized?q=<YOURNAME>
    """
    try:
        resp = requests.get(API_URL, params={"q": query}, timeout=timeout_s)
    except requests.RequestException as e:
        raise RuntimeError(f"Erreur réseau lors de l'appel API: {e}") from e

    # Gestion des erreurs HTTP (400, 429, 500, etc.)
    if not resp.ok:
        # On essaie d'extraire une erreur JSON si disponible, sinon texte brut
        details = ""
        try:
            details = resp.json()
        except ValueError:
            details = resp.text.strip()

        raise RuntimeError(
            f"Erreur API HTTP {resp.status_code} ({resp.reason}). Détails: {details}"
        )

    try:
        return resp.json()
    except ValueError as e:
        raise RuntimeError("Réponse non-JSON reçue (format inattendu).") from e


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Récupère une quote Trump personnalisée depuis whatdoestrumpthink.com"
    )
    parser.add_argument(
        "-q",
        "--query",
        default="Manon",
        help="Nom / sujet pour personnaliser la quote (ex: Manon)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=10,
        help="Timeout réseau en secondes (défaut: 10)",
    )
    parser.add_argument(
        "--raw",
        action="store_true",
        help="Afficher le JSON brut au lieu d'un affichage formaté",
    )
    args = parser.parse_args()

    try:
        data = fetch_personalized_quote(args.query, timeout_s=args.timeout)
    except RuntimeError as e:
        print(str(e), file=sys.stderr)
        return 1

    if args.raw:
        print(data)
        return 0

    message = data.get("message", "")
    nickname = data.get("nickname", "")
    pronoun = (data.get("nlp_attributes") or {}).get("pronoun", "")

    print(f"Sujet: {args.query}")
    if nickname:
        print(f"Surnom: {nickname}")
    if pronoun:
        print(f"Pronoun (NLP): {pronoun}")
    print("\nQuote:")
    print(message)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
