# Fábrica de Tiendas

Sistema para Claude Code que lleva una tienda DTC de **0 a anuncios corriendo**: calca una tienda ganadora sobre
Shopify con marca propia, investiga los anuncios de la competencia, recrea los ganadores en video con IA y los lanza
en Meta.

- **Instrucciones para Claude:** [`CLAUDE.md`](CLAUDE.md) (se carga solo al abrir Claude Code en esta carpeta).
- **Plugin por fases:** [`master-tiendas/`](master-tiendas/README.md) — directora, skills `tienda-*`, agentes,
  plantillas.
- **Videos con IA:** [`.claude/skills/fabrica-videos/`](.claude/skills/fabrica-videos/SKILL.md).

## Empezar

```
git clone <este repo> FabricaTiendas
cd FabricaTiendas
claude
```

Configura las llaves como variables de entorno (ver «Llaves» en `CLAUDE.md`) y crea la primera tienda:

```
python master-tiendas/scripts/nueva_tienda.py mi-marca --nombre "Mi Marca" --ref https://tienda-de-referencia.com/products/x
```

Después, en Claude Code: «sigamos con mi-marca».

## Qué no trae

Ningún dato de tiendas, cuentas ni empresas: las carpetas `tiendas/` quedan fuera del repo, y los scripts heredados
traen ids y nombres de ejemplo (`<ID>`, `marca1`, `tienda.myshopify.com`). Tampoco trae medios (videos, fotos, PDF)
ni la biblioteca de advertoriales.
