# mine2026 Combined Resourcepack

Este repositorio contiene los resourcepacks necesarios para los datapacks del servidor `mine2026`, combinados en un solo archivo para poder usar `resource-pack` global en `server.properties`.

## Contenido

- `original-resourcepacks/`: zips originales.
  - `1.2.5-backpacks.zip` (Backpacks by Eclipse Studios)
  - `Elytra Chestplate Resource Pack v2.6.1 Made By vipvincent.zip` (Elytra Chestplate by vipvincent)
  - `tool-trims.zip` (Tool Trims by JoeFly)
- `merged-resourcepack/`: árbol de assets combinado y listo para empaquetar.
- `mine2026-combined-resources.zip`: resourcepack combinado para subir a GitHub Releases.
- `mine2026-combined-resources.zip.sha1`: SHA1 del zip combinado.

## Cómo usar

### Subir el zip a GitHub Releases

1. Crea un repositorio público en GitHub (por ejemplo `tuusuario/mine2026-resourcepacks`).
2. Sube el contenido de este directorio al repo (commit + push).
3. Ve a la pestaña **Releases** y crea un release.
4. En el release, adjunta `mine2026-combined-resources.zip` como asset.
5. Copia la URL directa del asset, por ejemplo:

```
https://github.com/tuusuario/mine2026-resourcepacks/releases/download/v1/mine2026-combined-resources.zip
```

### Configurar server.properties

Edita `/mnt/hdd/minecraft/mine2026/server.properties` y deja estos valores:

```properties
resource-pack=https://github.com/tuusuario/mine2026-resourcepacks/releases/download/v1.0.2/mine2026-combined-resources.zip
resource-pack-sha1=57ab51b5d03109064edac895a71f08583b128913
resource-pack-id=
resource-pack-prompt=Se requiere el resourcepack del servidor para ver mochilas y trims correctamente.
require-resource-pack=true
```

> **Nota:** el SHA1 puede cambiar si regenerás el zip. Si lo hacés, recalculalo con:
> ```bash
> sha1sum mine2026-combined-resources.zip
> ```

### Reiniciar el servidor

```bash
cd /mnt/hdd/minecraft/mine2026
./run.sh
```

O si el servidor ya está corriendo, reinicialo.

## Qué se hizo

1. Se extrajeron los assets de los tres resourcepacks (Backpacks, Elytra Chestplate, Tool Trims).
2. Se aplicaron los overlays de Tool Trims para 1.21.1 (`assets-1-21-11`, `assets-26-1`) y se integraron directamente en `assets/` para que el pack combinado no dependa de overlays.
3. Se agregaron los assets de Elytra Chestplate (incluyendo `assets/minecraft/atlases/armor_trims.json` y texturas de alas).
4. Se agregaron los assets de Backpacks.
5. Se fusionaron los archivos compartidos:
   - `assets/minecraft/atlases/blocks.json` (se unieron los arrays `sources`).
   - `assets/minecraft/atlases/items.json` (se unieron los arrays `sources`).
   - `assets/minecraft/items/structure_block.json` (se unieron las entradas de `custom_model_data`).
6. Se generó un `pack.mcmeta` con `pack_format: 84` para Minecraft 1.21.1.
7. Se eliminó la basura `__MACOSX` y las carpetas de overlays vacías.

## Regenerar el zip

Si actualizás alguno de los resourcepacks originales, reemplazalos en `original-resourcepacks/` y ejecutá `merge.py`:

```bash
cd /tmp/opencode/mine2026-resourcepacks
python3 merge.py mine2026-combined-resources.zip \
  original-resourcepacks/1.2.5-backpacks.zip \
  "original-resourcepacks/Elytra Chestplate Resource Pack v2.6.1 Made By vipvincent.zip" \
  original-resourcepacks/tool-trims.zip
```

## Licencias

Los resourcepacks originales mantienen sus respectivas licencias. Este repo solo los agrupa para uso del servidor.
