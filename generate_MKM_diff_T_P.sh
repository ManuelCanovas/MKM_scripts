#!/bin/bash

temperaturas=(800 850 900 950 1000 1050 1100 1150 1200)
presiones=(1 10 20 30 40 50 60 70 80 90 100)

# Guardamos la ruta absoluta del ejecutable antes de entrar a ninguna subcarpeta
ejecutable="$(pwd)/../../bin/mkmcxx"

for T in "${temperaturas[@]}"
do
    echo "===================================================="
    echo "Procesando temperatura: T = $T K"
    echo "===================================================="
    
    template="input_${T}.0.mkm"
    
    if [ ! -f "$template" ]; then
        echo "Aviso: No se encuentra el archivo plantilla '$template'. Saltando esta temperatura..."
        continue
    fi

    carpetas_presiones=()

    for P in "${presiones[@]}"
    do
        dirname="temp_run_P${P}"
        mkdir -p "$dirname"
        carpetas_presiones+=("$dirname")

        sed "s/PRESSURE_VAR/$P/g" "$template" > "${dirname}/input.dat"

        echo "Ejecutando simulación para T = $T K y P = $P bar..."

        # Entrar, ejecutar usando la ruta absoluta y volver
        cd "$dirname"
        "$ejecutable" -i input.dat > log.txt 2>&1
        cd ..
    done

    temp_dir="$T"
    mkdir -p "$temp_dir"

    for i in "${!presiones[@]}"
    do
        p_val="${presiones[$i]}"
        tmp_folder="${carpetas_presiones[$i]}"
        
        rm -rf "${temp_dir}/${p_val}"
        mv "$tmp_folder" "${temp_dir}/${p_val}"
    done

    echo "Finalizado y organizado todo para la temperatura: $T K en la carpeta '${temp_dir}/'"
done

echo "¡Todas las simulaciones y organizaciones han finalizado con éxito!"
