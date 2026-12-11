The ${{env.FTILE_DK_BOARD}} has an on-board FPGA Download Cable II module which is used to program the FPGA via JTAG.

Perform the following steps to establish a JTAG connection with the ${{env.FTILE_DK_MODEL}}.

Pre-requisites:

* This walkthrough requires an OFS Agilex® PCIe Attach deployment environment. Refer to the [Getting Started Guide: OFS for Agilex® 7 PCIe Attach FPGAs (F-Series Development Kit (2xF-Tile))] for instructions on setting up a deployment environment.

* This walkthrough requires a workstation with ${{env.FTILE_DK_QUARTUS_PRO_VER_L}} tools installed, specifically the `jtagconfig` tool.

Steps:

1. Refer to the following figure for Steps 2 and 3.

  ![agilex_ftile_dev_kit](images/agilex_ftile_dev_kit.png)

2. Locate Single DIP Switch **SW2** and 4-position DIP switch **SW3** on the ${{env.FTILE_DK_MODEL}}. These switches control the JTAG setup for the board. Ensure that both **SW2** and **SW3.3** are set to `ON`.

3. Locate the **J10** Micro-USB port on the ${{env.FTILE_DK_MODEL}}. Connect a Micro-USB to USB-A cable between the **J10** port and the workstation that has Quartus Prime Pro tools installed.

4. Use the `jtagconfig` tool to check that the JTAG chain contains the ${{env.FTILE_DK_MPN}} device.

    ```bash
    <QUARTUS_INSTALL_DIR>/${{env.FTILE_DK_QUARTUS_PRO_VER_S}}/quartus/bin/jtagconfig
    ```

    Example expected output:

    ```bash
    1) Agilex F-Series FPGA Dev Kit [1-6]
    0343B0DD   AGFB027R24C(.|R2|R0)/..
    020D10DD   VTAP10
    ```

This concludes the walkthrough for establishing a JTAG connection on the ${{env.FTILE_DK_MODEL}}.