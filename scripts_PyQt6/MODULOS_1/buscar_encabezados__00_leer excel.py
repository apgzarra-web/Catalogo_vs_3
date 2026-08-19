

def buscar_encabezados(df, max_filas=10):
    """Busca los encabezados reales en las primeras filas del DataFrame"""
    columnas_objetivo = ['CODIGO', 'DESCRIPCION', 'PRECIO', 'UNIDAD', 'CAJA', 'FAMILIAS', 'PROVEEDOR', 'PROMOCIONES']
    
    for fila in range(min(max_filas, len(df))):
        fila_valores = df.iloc[fila].astype(str).str.upper()
        coincidencias = sum(1 for col in columnas_objetivo if any(col in val for val in fila_valores))
        
        if coincidencias >= 4:  # Al menos 4 columnas objetivo encontradas
            print(f"   ✅ Encabezados encontrados en fila {fila}")
            # Usar esta fila como encabezados
            nuevos_encabezados = df.iloc[fila].tolist()
            df_nuevo = df.iloc[fila+1:].copy()
            df_nuevo.columns = nuevos_encabezados
            return df_nuevo, fila