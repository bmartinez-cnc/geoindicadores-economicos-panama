import pandas as pd
import numpy as np

# =====================================================
# 1. CARGA DE DATOS
# =====================================================

df = pd.read_excel("datos_icpp.xlsx")

variables = [
    "PIB_pc",
    "Tasa_Desocu",
    "Inf_Prov",
    "Edu_Nivel",
    "Dens_Pob",
    "PLS1",
    "PIB_Part"
]

df = df.dropna(subset=variables).copy()

# =====================================================
# 2. ESTRUCTURA GLOBAL DEL SISTEMA (CORRELACIONES)
# =====================================================

corr = df[variables].corr()

print("\n📊 MATRIZ DE CORRELACIONES (SISTEMA TERRITORIAL)")
print(corr.round(2))

# Extraer relaciones fuertes del sistema
relaciones_fuertes = []

for v1 in variables:
    for v2 in variables:
        if v1 >= v2:
            continue

        r = corr.loc[v1, v2]

        if abs(r) >= 0.6:
            relaciones_fuertes.append({
                "variable_1": v1,
                "variable_2": v2,
                "correlacion": round(r, 3),
                "tipo": "positiva" if r > 0 else "negativa"
            })

relaciones_df = pd.DataFrame(relaciones_fuertes)

print("\n🔗 RELACIONES ESTRUCTURALES FUERTES")
print(relaciones_df)

# =====================================================
# 3. POSICIÓN TERRITORIAL (Z-SCORES)
# =====================================================

df_z = df.copy()

for v in variables:
    df_z[f"z_{v}"] = (df[v] - df[v].mean()) / df[v].std()

# =====================================================
# 4. PERFIL TERRITORIAL (DERIVADO DE POSICIÓN)
# =====================================================

def generar_perfil(row):
    perfil = []

    if row["z_PIB_pc"] > 1:
        perfil.append("PIB alto")
    elif row["z_PIB_pc"] < -1:
        perfil.append("PIB bajo")

    if row["z_Edu_Nivel"] > 1:
        perfil.append("educación alta")
    elif row["z_Edu_Nivel"] < -1:
        perfil.append("educación baja")

    if row["z_Inf_Prov"] > 1:
        perfil.append("alta informalidad")
    elif row["z_Inf_Prov"] < -1:
        perfil.append("baja informalidad")

    if row["z_Dens_Pob"] > 1:
        perfil.append("alta densidad")
    elif row["z_Dens_Pob"] < -1:
        perfil.append("baja densidad")

    if row["z_PIB_Part"] > 1:
        perfil.append("alta participación económica")
    elif row["z_PIB_Part"] < -1:
        perfil.append("baja participación económica")

    return ", ".join(perfil)

df_z["perfil_basico"] = df_z.apply(generar_perfil, axis=1)

# =====================================================
# 5. CLASIFICACIÓN TERRITORIAL (SIN PESOS, SOLO SISTEMA)
# =====================================================

def clasificar(row):
    score = 0

    # sistema estructural simple basado en posiciones
    score += row["z_PIB_pc"]
    score += row["z_Edu_Nivel"]
    score -= row["z_Inf_Prov"]
    score += row["z_Dens_Pob"]
    score += row["z_PIB_Part"]

    if score >= 2:
        return "🟦 nodo estructurado"
    elif score >= 0:
        return "🟧 transición territorial"
    else:
        return "🟥 periferia estructural"

df_z["alineacion_sistema"] = df_z.apply(clasificar, axis=1)

# =====================================================
# 6. NARRATIVA TERRITORIAL (DERIVADA DEL SISTEMA)
# =====================================================

def narrativa(row):
    partes = []

    if row["z_PIB_pc"] > 1:
        partes.append("alta concentración económica")
    if row["z_Edu_Nivel"] > 1:
        partes.append("capital humano elevado")
    if row["z_Inf_Prov"] > 1:
        partes.append("estructura laboral informal dominante")
    if row["z_Dens_Pob"] > 1:
        partes.append("alta densidad urbana")
    if row["z_PIB_Part"] > 1:
        partes.append("fuerte peso económico nacional")

    if row["z_PIB_pc"] < -1:
        partes.append("baja actividad económica")
    if row["z_Edu_Nivel"] < -1:
        partes.append("bajo capital humano")
    if row["z_Inf_Prov"] < -1:
        partes.append("baja informalidad relativa")

    if len(partes) == 0:
        return "perfil intermedio dentro del sistema territorial"

    return " + ".join(partes)

df_z["narrativa_territorial"] = df_z.apply(narrativa, axis=1)

# =====================================================
# 7. OUTPUT FINAL PARA STREAMLIT
# =====================================================

output = df_z.copy()

output_final = output[
    ["Provincia", "alineacion_sistema", "perfil_basico", "narrativa_territorial"]
]

# agregar z-scores si quieres debug visual
for v in variables:
    output_final[f"z_{v}"] = df_z[f"z_{v}"]

# =====================================================
# 8. EXPORTAR
# =====================================================

output_final.to_excel("motor_territorial_v4.xlsx", index=False)

print("\n✅ MOTOR TERRITORIAL EJECUTADO")
print("📁 Archivo generado: motor_territorial_v4.xlsx")

print("\n🧠 EJEMPLO RESULTADO:")
print(output_final[["Provincia", "alineacion_sistema", "narrativa_territorial"]].head().to_string())