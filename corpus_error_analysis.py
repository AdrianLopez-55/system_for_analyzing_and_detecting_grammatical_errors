import json
import re
import pandas as pd

# ================================
# === 1. Cargar corpus ===
# ================================
with open("Corpus_estructurado.json", "r", encoding="utf-8") as f:
    data = json.load(f)

textos = [item["texto_original"] for item in data if item.get("texto_original")]

# ================================
# === 2. Definir errores detallados ===
# ================================
errores_detallados = {
    "Falta de tilde en palabras comunes": {"patron": r"\b(informacion|educacion|gestion|tecnica|politica|administracion|fisica|publico|etica|logica)\b", "categoria": "Ortografía"},
    "Oraciones sin comenzar con mayúscula": {"patron": r"(?:^|\.\s)[a-z]", "categoria": "Ortografía"},
    "Uso incorrecto de 'y' antes de 'i'": {"patron": r"\by\s+i[aeou]", "categoria": "Gramatical"},
    "Repetición de palabras seguidas": {"patron": r"\b(\w+)\s+\1\b", "categoria": "Estilístico"},
    "Ausencia de coma en enumeraciones": {"patron": r"\b\w+\s\w+\s(y|e|o)\s\w+\b", "categoria": "Puntuación"},
    "Conectores repetidos o mal usados": {"patron": r"\b(por lo tanto|así que|sin embargo)\s+\1\b", "categoria": "Estilístico"},
    "Uso redundante de 'que'": {"patron": r"\bque\s+que\b", "categoria": "Estilístico"},
    "Palabras vagas o ambiguas": {"patron": r"\b(cosa|tema|aspecto|elemento|algo|alguien)\b", "categoria": "Léxico"},
    "Preposición incorrecta 'a el' o 'de el'": {"patron": r"\b(a|de)\s+el\b", "categoria": "Gramatical"},
    "Pasiva incorrecta con 'fue + participio'": {"patron": r"\bfue\s+\w+(ado|ido)\b", "categoria": "Gramatical"},
    "Verbos sin concordancia con el sujeto": {"patron": r"\blas\s+\w+(\u00f3|aron)\b", "categoria": "Gramatical"},
    "Uso incorrecto del infinitivo": {"patron": r"\bpor\s+\w+ar\b", "categoria": "Gramatical"},
    "Exceso de conectores en un párrafo": {"patron": r"(por lo tanto|además|sin embargo|de hecho|en cambio)", "categoria": "Estilístico"},
    "Comillas mal utilizadas": {"patron": r"[“”´`]", "categoria": "Puntuación"},
    "Uso de etc. sin coma previa": {"patron": r"[^,]\setc\.", "categoria": "Puntuación"},
    "Tilde innecesaria": {"patron": r"\b(sólo|ésta|ése|aquél)\b", "categoria": "Ortografía"},
    "Discordancia de número o género": {"patron": r"\bla\s+niños|los\s+niña|las\s+hombres|el\s+mujeres\b", "categoria": "Gramatical"},
    "Uso incorrecto de tiempos verbales": {"patron": r"\bayer\s+voy\b|\bmanana\s+fui\b", "categoria": "Gramatical"},
    "Gerundio inadecuado": {"patron": r"\bestando\s+\w+|\bsiendo\s+\w+", "categoria": "Gramatical"},
    "Dequeísmo": {"patron": r"\bpienso\s+de\s+que\b", "categoria": "Gramatical"},
    "Queísmo": {"patron": r"\bme\s+alegro\s+que\b", "categoria": "Gramatical"},
    "Informalidad o lenguaje coloquial": {"patron": r"\bchevere|bacan|guay|jato|pata|nose\b", "categoria": "Estilo"},
    "Falta de claridad o concisión": {"patron": r"(\bde\b\s*){5,}", "categoria": "Estilo"},
    "Generalizaciones excesivas": {"patron": r"\btodos\s+los|nadie\s+puede|siempre\s+se\b", "categoria": "Argumentativo"},
    "Sesgos o estereotipos": {"patron": r"\blas\s+mujeres\s+no\s+pueden|los\s+hombres\s+deben\b", "categoria": "Ideológico"},
    "Uso excesivo de voz pasiva": {"patron": r"\b(fue|fueron|es|son)\s+\w+(ado|ido)\b", "categoria": "Estilo"},
    "Uso de primera persona": {"patron": r"\byo\b|\bnosotros\b|\bmi\b", "categoria": "Estilo"},
    "Oraciones complejas y largas": {"patron": r"(,\s*){4,}", "categoria": "Estilístico"},
    "Espaciado incorrecto": {"patron": r"\w{2,}\s{2,}\w{2,}", "categoria": "Formato"}
}

# ================================
# === 3. Detectar errores por tipo ===
# ================================
resultados = []
total_textos = len(textos)

for tipo_error, info in errores_detallados.items():
    frecuencia = sum(1 for texto in textos if re.search(info["patron"], texto, flags=re.IGNORECASE))
    resultados.append({
        "Tipo de Error": tipo_error,
        "Categoría": info["categoria"],
        "Frecuencia": frecuencia
    })

df_errores = pd.DataFrame(resultados).sort_values(by="Frecuencia", ascending=False).reset_index(drop=True)

print("\n=== Tipos de errores encontrados y su frecuencia ===")
print(df_errores)

# ================================
# === 4. Encontrar los párrafos con más errores ===
# ================================
conteo_textos = []

for texto in textos:
    errores_en_texto = 0
    detalles = []
    for tipo_error, info in errores_detallados.items():
        matches = re.findall(info["patron"], texto, flags=re.IGNORECASE)
        if matches:
            errores_en_texto += len(matches)
            detalles.append(f"{tipo_error}: {len(matches)}")
    if errores_en_texto > 0:
        conteo_textos.append({
            "Texto": texto,
            "Número de errores": errores_en_texto,
            "Detalles": "; ".join(detalles)
        })

# Ordenar y mostrar los 5 párrafos con más errores
df_top_errores = pd.DataFrame(conteo_textos).sort_values(by="Número de errores", ascending=False).head(5)

print("\n=== Top 5 párrafos con mayor número de errores ===")
for i, row in df_top_errores.iterrows():
    print(f"\n--- Párrafo {i+1} ---")
    print(f"Número de errores: {row['Número de errores']}")
    print(f"Detalles: {row['Detalles']}")
    print(f"Texto:\n{row['Texto']}\n")
