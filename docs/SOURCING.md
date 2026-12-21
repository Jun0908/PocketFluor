# OpenFlexure reference build · Sourcing in Japan

The PocketFluor PC demo runs on an existing PC. This guide covers a separate physical reference build following the **OpenFlexure Microscope v7.0.0-beta6 low-cost optical configuration**. It uses transmitted white light, the reversed lens from a Raspberry Pi Camera Module V2 and a motorised flexure stage. Part numbers and quantities below are for one microscope. Use the upstream bill of materials for exact fasteners, tools and consumables. [Build guide](https://build.openflexure.org/openflexure-microscope/v7.0.0-beta6/low_cost_microscope.html) · [Official BOM and CSV](https://build.openflexure.org/openflexure-microscope/v7.0.0-beta6/low_cost_microscope_BOM.html)

## Purchase list

Listed prices checked **2026-12-17 JST**. Check delivery to Japan, current stock, total cost and taxes before ordering.

| Part | Qty | Where to order and what to select |
|---|---:|---|
| Raspberry Pi Camera Module V2, SC0023 | 1 | [Akizuki 110518](https://akizukidenshi.com/catalog/g/g110518/) lists ¥3,300 with no incoming date. [RS Japan 913-2664](https://jp.rs-online.com/web/p/raspberry-pi-cameras/9132664) lists ¥4,257 and an estimated arrival in January 2027 at the time of checking. Check the live order estimate first. Match the **SC0023 / IMX219** camera and its lens to the upstream printed mount. |
| Raspberry Pi 4 Model B, 2 GB | 1 | [Akizuki 114839](https://akizukidenshi.com/catalog/g/g114839/) lists ¥12,680. Reuse a Pi 4 when available. For the 2 GB board, choose the v2.11.0 Full image or the v3 beta Lite image as described in the installation guide. Select the [OpenFlexure software image](https://openflexure.org/projects/microscope/install) for the documented configuration. |
| 200 mm camera ribbon cable | 1 | Select **15 pins, 1 mm pitch, Type B**. Match the contact orientation to the upstream specification. [Cable specifications and supplier part numbers](https://build.openflexure.org/openflexure-microscope/v7.0.0-beta6/parts/electronics/camera_cable_200mm.html) |
| microSD and USB-C power supply | 1 each | Choose an **A1 or A2, U3 or faster** microSD card. For the assembled Pi and HAT stack, use a supply that meets the upstream specification. Reuse compatible accessories on hand. [Power supply reference](https://build.openflexure.org/openflexure-microscope/v7.0.0-beta6/parts/electronics/RaspberryPi_PowerSupply.html) · [Upstream wiring](https://build.openflexure.org/openflexure-microscope/v7.0.0-beta6/low_cost_microscope/wiring.html) |
| Sangaboard v0.5, Pi HAT variant | 1 | [TauLab Sangaboard v5](https://taulab.eu/openflexure/5-sangaboard-v5.html), £28. Confirm the actual stacked header height before selecting the electronics drawer. The stock STL is for a Pi 4 and 11 mm headers. |
| White LED and condenser kit | 1 | [TauLab OFMv7 Illumination Kit](https://taulab.eu/openflexure/4-ofmv7-illumination-kit.html), £10. Includes the LED module, cable, diffuser and condenser lens. Use the Sangaboard constant-current output as shown in the wiring guide. |
| Screws, nuts, washers, O-rings and oil | 1 kit | [TauLab OFMv7 Bag of Bits](https://taulab.eu/openflexure/3-ofmv7-bag-of-bits.html), £24. Compare the kit contents with the pinned BOM and add any workshop tools or consumables needed. |
| 5 V 28BYJ-48 stepper motors | 3 | [TauLab motors](https://taulab.eu/openflexure/9-stepper-motor.html), £3.50 each, or [Akizuki 113256](https://akizukidenshi.com/catalog/g/g113256/), ¥250 each. For a different supplier, verify shaft dimensions, connector and wire order against the Sangaboard before powering the assembly. |
| Printed body, optics mounts, gears and assembly tools | 1 set | Order the stock STL set through [PCBWay 3D Printing](https://www.pcbway.com/rapid-prototyping/3d-printing/) using the procedure below. |
| Arduino UNO Q, reference purchase link | Optional | [Switch Science 10790](https://www.switch-science.com/products/10790/), ¥9,900 for the 2 GB / 16 GB version. The PC demo requires only a PC. The upstream OpenFlexure reference build uses the Pi 4 and Sangaboard. |

For consolidated orders, combine the board, illumination kit, fastener kit and three motors at TauLab (£72.50 before shipping and any import charges). TauLab ships from the UK. Check delivery to your postcode and combine the four lines in one order. [TauLab shipping information](https://taulab.eu/content/4-about-us) For domestic electronics, start with Akizuki for the Pi and accessories, then check RS Japan for the standard V2 camera if Akizuki has no stock. The 200 mm ribbon cable can be ordered by the supplier part number in the specification above.

## Order the prints through PCBWay

1. Download the [18 official production STLs](https://build.openflexure.org/openflexure-microscope/v7.0.0-beta6/low-cost-stls.zip) and unzip them. Use the [printer-test page](https://build.openflexure.org/openflexure-microscope/v7.0.0-beta6/low_cost_microscope/test_your_printer.html) to obtain `leg_test.stl` and `nut_trap_test.stl`.
2. Upload the STLs to PCBWay for two quotes, the two test files and the 18 production files. Select **3D Printing → PLA → FDM**, **mm**, **100% scale**, and **quantity 1 per STL set**. Gears, feet and some tools share a single STL. Quantity 1 means one complete copy of all geometry in that file. Verify the resulting part count with PCBWay. [Official production file list](https://build.openflexure.org/openflexure-microscope/v7.0.0-beta6/low_cost_microscope/printing.html)
3. Request **0.4 mm nozzle, 0.2 mm layers and no supports**. Use opaque black PLA for the lens spacer and dark opaque PLA for the condenser arm. Opaque black for the whole set is an easy way to group the order. Keep the model orientation and built-in brims. Include the [English quote notes](PCBWAY-QUOTE.txt) so the fabricator can check slicing and preserve the flexure gaps.
4. Use the delivered test pieces to check the leg bridge, detachable brim and M3 nut trap before committing to the production set. Ask for a preview of the body and stand slicing and confirm lead time, shipping and any multi-part fees. The supplied electronics drawer fits the specified 11 mm header stack. Check the stack before placing the final order.
5. Follow the upstream steps for cleaning up the printed parts, assembling the flexures and motors, reversing the V2 lens, fitting the condenser and wiring the Pi and Sangaboard. [Assembly instructions](https://build.openflexure.org/openflexure-microscope/v7.0.0-beta6/low_cost_microscope.html)

## 日本からの注文順

1. **標準カメラV2の入荷から確認**。秋月電子の110518とRSの913-2664は同じ標準V2の販売先です。注文画面で到着日を確認します。
2. **専門部品はTauLabでまとめる**。Sangaboard v5、白色照明キット、ねじ・Oリングのキット、モーター3個を同じカートへ。手持ちのPi 4、microSD、規格の合う電源は再利用できます。
3. **造形はPCBWayへ**。公式の試験STL 2点と本番STL 18点を分けて見積もります。日本への送料、多部品STLの追加工賃、積層条件を確認します。レンズ周りには不透明な黒を指定します。

[PC実演の手順に戻る](../README.md)
