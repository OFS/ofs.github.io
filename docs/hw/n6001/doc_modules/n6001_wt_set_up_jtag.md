Perform the following steps to set up a JTAG connection to the ${{env.N6001_BOARD}}.

Pre-requisites:

* This walkthrough requires an OFS Agilex® PCIe Attach deployment environment. Refer to the [Getting Started Guide: OFS for Agilex® 7 PCIe Attach FPGAs (Silicom FPGA SmartNIC N6010/N6011)] for instructions on setting up a deployment environment.

* This walkthrough requires a workstation with ${{env.N6001_QUARTUS_PRO_VER_L}} tools installed, specifically the `jtagconfig` tool.

* This walkthrough requires an [Altera Download Cable II].

Steps:

1. Set the board switches to dynamically select either the ${{env.N6001_DEVICE}} or MAX® 10 device on the JTAG chain.

   1. Set SW1.1=ON as shown in the next image. The switches are located at the back of the ${{env.N6001_BOARD}}.

   ![](images/n6000_sw2_position_0_for_agilex_jtag.png)

2. The ${{env.N6001_BOARD}} has a 10 pin JTAG header on the top side of the board. Connect an Altera FPGA Download II Cable to the JTAG header of the ${{env.N6001_BOARD}} as shown in picture below. This picture shows the ${{env.N6001_BOARD}} card installed in the middle bay, top slot of a SuperMicro® SYS-220HE-FTNR server where the lower slot does not have card installed allowing the Altera Download II cables to pass through removed the slot access. 

  ![](images/n6000_jtag_connection.png)

  >**Note:** If using the Intel FGPA download Cable on Linux, add the udev rule as described in [Altera Download Cable Driver for Linux].

3. Set the JTAG chain to select the ${{env.DEVICE}} as the target by writing to the JTAG enable register in the BMC (Register `0x378`). This is done via PMCI registers `0x2040C` and `0x20400`.

  >**Note:** The commands below are targeted to a board with PCIe B:D.F of 98:00.0. Use the correct PCIe B:D.F of your card.

  ```bash
  sudo opae.io init -d 0000:98:00.0 $USER
  sudo opae.io -d 0000:98:00.0 -r 0 poke 0x2040c 0x100000000
  sudo opae.io -d 0000:98:00.0 -r 0 poke 0x20400 0x37800000002
  sudo opae.io release -d 0000:98:00.0
  ```

  >**Note:** To later re-direct the JTAG back to the MAX 10 device, execute the following commands.

  ```bash
  sudo opae.io init -d 0000:b1:00.0 $USER
  sudo opae.io -d 0000:b1:00.0 -r 0 poke 0x2040c 0x000000000
  sudo opae.io -d 0000:b1:00.0 -r 0 poke 0x20400 0x37800000002
  sudo opae.io release -d 0000:b1:00.0
  ```

  Optionally, rather than dynamically commanding ${{env.N6001_DEVICE}}/MAX10 selection with the PMCI register settings, you can fix the selection with the following switch settings shown in the table below:

  | SW1.1 | SW2  | JTAG Target                                                  |
  | ----- | ---- | ------------------------------------------------------------ |
  | OFF   | OFF  | ${{env.N6001_DEVICE}}                                             |
  | OFF   | ON   | MAX® 10 FPGA                                                 |
  | ON    | X    | ${{env.N6001_DEVICE}} if BMC register `0x378=0x1` |
  | ON    | X    | MAX® 10 FPGA if BMC register `0x378=0x0` |

4. Use the `jtagconfig` tool to check that the JTAG chain contains the ${{env.N6001_MPN}} device.

  ```bash
  <QUARTUS_INSTALL_DIR>/${{env.N6001_QUARTUS_PRO_VER_S}}/quartus/bin/jtagconfig
  ```

  Example expected output:

  ```bash
  TBD
  ```