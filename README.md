# Farul Cinematic 3D

Scenă 3D interactivă reprezentând un far de noapte cu iluminare dinamică, umbră proiectată și elemente animate.

## Tehnologii utilizate

| Tehnologie | Rol |
|---|---|
| **Python 3** | Limbajul principal de programare |
| **PyGame** | Crearea ferestrei, bucla de evenimente, input tastatură/mouse, overlay 2D (HUD) |
| **PyOpenGL** | Wrapper Python pentru API-ul OpenGL — randare 3D, transformări, iluminare |
| **OpenGL (Fixed Pipeline)** | Geometrie 3D, materiale Phong, blend alfa, depth test |
| **GLU (OpenGL Utility Library)** | Primitive complexe: cilindri, conuri, sfere (`gluCylinder`, `gluSphere`, `gluDisk`) |

## Concepte OpenGL aplicate

- **Iluminare Phong** — două surse de lumină: ambientală (`GL_LIGHT0`) și spotlight dinamic (`GL_LIGHT1`) cu atenuare
- **Proiecție planară de umbră** — matricea de umbră calculată matematic și aplicată via `glMultMatrixf`
- **Blending alfa** (`GL_BLEND`) — con volumetric semitransparent și umbră translucidă
- **Transformări ierarhice** — `glPushMatrix` / `glPopMatrix` pentru construcția modulară a scenei
- **Animație sinusoidală** — legănatul bărcii (ruliu, tangaj, bob) și pâlpâitul becului bazate pe funcții `sin(t)`

## Structura proiectului

```
far8_0.py   — codul sursă complet
README.md   — documentația
Imagine_far.png — captură de ecran a scenei
Imagine_far2.png — captură de ecran a scenei
Imagine_far3.png — captură de ecran a scenei
```

## Rulare

```bash
pip install pygame PyOpenGL PyOpenGL-accelerate
python Scena_3d_LightHouse.py
```

## Scenă

Scena include: far cu spotlight rotativ, barcă cu vele animată de valuri, cer cu 350 de stele cu efect de twinkle și umbră dinamică proiectată pe suprafața oceanului în funcție de direcția farului.
