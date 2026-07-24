import os
import glob

# Temperaturas de 800 a 1200 K cada 50 K (incluidas)
temperaturas = range(800, 1251, 50)
# Lista de presiones utilizada en las simulaciones
presiones = [1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]

# 1. Leer dinámicamente las especies gaseosas (inSite = 0) desde un archivo input.mkm de ejemplo
gases_fase_gas = []
template_ejemplo = None
for temp in temperaturas:
    candidato = f"{temp}/input_{temp}.0.mkm"
    if os.path.isfile(candidato):
        template_ejemplo = candidato
        break
    candidato_raiz = f"input_{temp}.0.mkm"
    if os.path.isfile(candidato_raiz):
        template_ejemplo = candidato_raiz
        break

if template_ejemplo:
    print(f"Leyendo especies gaseosas desde la plantilla: '{template_ejemplo}'...")
    try:
        with open(template_ejemplo, 'r') as f:
            leyendo_compuestos = False
            for line in f:
                stripped = line.strip()
                
                # Detectar el bloque de compuestos
                if "&compounds" in stripped.lower():
                    leyendo_compuestos = True
                    continue
                
                # Si estamos leyendo y encontramos el final de sección (líneas vacías u otro bloque), paramos
                if leyendo_compuestos and (not stripped or stripped.startswith("&")):
                    if gases_fase_gas:
                        break
                    continue
                
                if leyendo_compuestos and not stripped.startswith("#"):
                    # El formato es: Nombre; isSite; Concentration ...
                    parts = [p.strip() for p in stripped.split(";")]
                    if len(parts) >= 2:
                        nombre = parts[0]
                        try:
                            in_site_val = int(parts[1])
                            if in_site_val == 0:
                                gases_fase_gas.append(nombre)
                        except ValueError:
                            pass
    except Exception as e:
        print(f"No se pudo parsear automáticamente el template: {e}")

if not gases_fase_gas:
    print("Aviso: No se detectaron gases automáticamente. Usando lista por defecto común.")
    gases_fase_gas = ["CH4", "H2", "C2H2", "C2H4", "C2H6"]
else:
    print(f"Especies en fase gas detectadas (inSite = 0): {gases_fase_gas}")

print("\nBuscando y procesando archivos para cada gas...")

# Diccionario para almacenar los datos de salida de cada gas
datos_por_gas = {gas: [] for gas in gases_fase_gas}

for temp in temperaturas:
    temp_dir = str(temp)
    if not os.path.isdir(temp_dir):
        continue
    
    for pres in presiones:
        pres_dir = os.path.join(temp_dir, str(pres))
        if not os.path.isdir(pres_dir):
            continue
            
        pattern = os.path.join(pres_dir, "SEQUENCERUN*", "*K", "derivatives.dat")
        matches = glob.glob(pattern)
        
        if not matches:
            pattern = os.path.join(pres_dir, "SEQUENCERUN*", "range", "derivatives.dat")
            matches = glob.glob(pattern)
        
        if not matches:
            continue
            
        deriv_file = matches[0]
        
        try:
            with open(deriv_file, 'r') as f:
                lines = [line.strip() for line in f if line.strip()]
                
            if len(lines) < 2:
                continue
                
            headers = lines[0].split()
            last_line_values = lines[-1].split()
            
            for gas in gases_fase_gas:
                gas_index = None
                for idx, h in enumerate(headers):
                    if h == gas:
                        gas_index = idx
                        break
                
                if gas_index is not None and len(last_line_values) > gas_index:
                    tof_value = last_line_values[gas_index]
                    
                    linea_resultado = f"{float(pres):.5f}\t{float(temp):.5f}\t{float(tof_value)}"
                    datos_por_gas[gas].append(linea_resultado)
                
        except Exception as e:
            print(f"Error procesando {deriv_file}: {e}")

# Guardar un archivo de salida independiente para cada gas (gas.dat) con la cabecera Pressure    Temperature    TOF
archivos_generados = 0
for gas, output_data in datos_por_gas.items():
    if output_data:
        nombre_archivo_salida = f"{gas}.dat"
        with open(nombre_archivo_salida, "w") as out:
            out.write("Pressure\tTemperature\tTOF\n")
            out.write("\n".join(output_data) + "\n")
        print(f"-> Archivo generado: '{nombre_archivo_salida}' con {len(output_data)} registros.")
        archivos_generados += 1

print(f"\n¡Proceso completado con éxito! Se han generado {archivos_generados} archivos de salida.")
