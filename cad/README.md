# PocketFluor Rev B enclosure study

**[Download the editable Autodesk Fusion archive](https://github.com/Jun0908/PocketFluor/raw/refs/heads/main/cad/fusion/PocketFluor_RevB_Standard.f3d)** · [STEP geometry](fusion/PocketFluor_RevB_Standard.step)

This mechanical study explores an electronics bay with USB-C access and a separate height-adjustable camera carrier. It includes a lower shell, a vented cover and a plate for the IMX519 camera concept. The OpenFlexure microscope used as a visual reference in the PC demo has its own [hardware guide](../docs/SOURCING.md).

![Three Rev B parts rendered from the printable meshes, with their measured dimensions](revb-parts.png)

## Open and edit in Fusion

1. Open `PocketFluor_RevB_Standard.f3d` in Autodesk Fusion from the Data Panel using **Upload**. In the design Browser, expand **Bodies** to inspect **Lower**, **Cover** and **Carrier**. [Autodesk archive instructions](https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/How-to-make-a-local-archive-back-up-file-in-Fusion-360.html)
2. Choose **Design → Solid → Modify → Change Parameters** and expand **User Parameters**. [Autodesk parameter editing guide](https://help.autodesk.com/view/fusion360/ENU/?contextId=SLD-MODIFY-CHANGE-PARAMETERS)
3. As an exercise, change `carrierHeight` from **110 mm** to **120 mm**. Inspect the carrier in a side view. Its lower face should move up by 10 mm while the lower shell and cover keep their positions. The parameter positions the carrier in CAD. Select an optical working distance on the bench for your camera and lens.

| User parameter | Default | Controls |
|---|---:|---|
| `footHeight` | 7 mm | Clearance under the base for bottom nuts and washers |
| `deckThickness` | 3 mm | Base plate thickness |
| `boardLift` | 7 mm | Base top to the underside of the circuit board |
| `bayHeight` | 21 mm | Base top to the underside of the cover |
| `lidThickness` | 3 mm | Cover thickness |
| `carrierHeight` | 110 mm | Sample plane to the underside of the carrier in CAD |

## Body files

Each STL contains one body in millimetres. The STEP contains the three bodies at the default assembly positions. Keep the `.f3d` as the editable source; export individual bodies after changing dimensions.

| Body | What it does | Extent (mm) | File |
|---|---|---:|---|
| Lower | Holds the electronics and frames the sample window | 156 × 72 × 31 | [STL](stl/PocketFluor_RevB_Lower.stl) |
| Cover | Closes the electronics bay and provides vent slots | 84 × 72 × 3 | [STL](stl/PocketFluor_RevB_Cover.stl) |
| Carrier | Holds the camera and slides on four M4 rods during manual adjustment | 64 × 64 × 7.5 | [STL](stl/PocketFluor_RevB_Carrier.stl) |

The carrier models a **21 × 12.5 mm** camera hole pattern from the published Arducam drawing. Check the board you intend to mount and the USB-C plug against the design before getting a print quote. The rods, fasteners and electronics are separate hardware. See the [design references](../THIRD_PARTY.md).
