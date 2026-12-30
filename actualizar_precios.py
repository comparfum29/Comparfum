import json
from datetime import datetime, timezone
from pathlib import Path
import urllib.request

FUENTES = [
    {
        "id": "sauvage-edt-100",
        "marca": "Dior",
        "nombre": "Sauvage",
        "concentracion": "EDT",
        "ml": 100,
        "genero": "masculino",
        "imagen": "./img/sauvage-edt-100.jpg",
        "tienda": "Tienda Feed Ejemplo",
        "url": "https://ejemplo.com/sauvage-edt-100",
        "feed_json_url": "",  # Opcional: URL de JSON/API pública o feed propio
        "fallback": {"precio": 185000, "stock": True, "cuotas": 6, "envio_gratis": True},
    }
]


def obtener_oferta(item: dict) -> dict:
    feed_url = item.get("feed_json_url")
    if feed_url:
        try:
            with urllib.request.urlopen(feed_url, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            precio = float(data["precio"])
            stock = bool(data.get("stock", False))
            cuotas = int(data.get("cuotas", 1))
            envio_gratis = bool(data.get("envio_gratis", False))
        except Exception:
            fb = item["fallback"]
            precio, stock, cuotas, envio_gratis = (
                fb["precio"], fb["stock"], fb["cuotas"], fb["envio_gratis"]
            )
    else:
        fb = item["fallback"]
        precio, stock, cuotas, envio_gratis = (
            fb["precio"], fb["stock"], fb["cuotas"], fb["envio_gratis"]
        )

    ml = item["ml"]
    return {
        "tienda": item["tienda"],
        "precio": precio,
        "precio_por_ml": round(precio / ml, 2) if ml else None,
        "cuotas": cuotas,
        "envio_gratis": envio_gratis,
        "stock": stock,
        "url": item["url"],
    }


def main() -> None:
    perfumes = []
    for item in FUENTES:
        oferta = obtener_oferta(item)
        perfumes.append({
            "id": item["id"],
            "marca": item["marca"],
            "nombre": item["nombre"],
            "concentracion": item["concentracion"],
            "ml": item["ml"],
            "genero": item["genero"],
            "imagen": item["imagen"],
            "ofertas": [oferta],
        })

    payload = {
        "metadata": {
            "actualizado_en": datetime.now(timezone.utc).isoformat(),
            "moneda": "ARS",
            "frecuencia": "diaria",
        },
        "perfumes": perfumes,
    }

    Path("precios.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
