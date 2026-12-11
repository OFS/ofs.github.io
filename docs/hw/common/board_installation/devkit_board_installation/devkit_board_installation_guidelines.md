# Board Installation Guidelines: Agilex® 7 FPGA F-Series Development Kit (2x F-Tile) and Agilex® 7 FPGA I-Series Development Kit (2x R-Tile and 1xF-Tile)

Last updated: **December 11, 2026** 

## 1.0 Introduction

### 1.1 About This Document

The purpose of this document is to educate users of the following acceleration platforms on board installation and server environment setup for the F-Series (2x F-Tile) and I-Series (2x R-Tile and 1xF-Tile) Development Kits. After reading the document a user shall be able to:

- Safely install and remove a development kit
- Set up their server BIOS with the recommended settings
- Learn about thermal cooling requirements for their platform

This document will include notes where board installation or information differs between platforms. If no such note exists, you may assume it is applicable to both platforms.

### 1.2 Audience

The information in this document is intended for customers evaluating the PCIe Attach shell on supported development kit platforms. This reference is a starting point for evaluation and development of the OFS compliant shell designs and workloads. This document will not cover software installation or platform validation, as those are shown in their respective documents.

*Note: Code command blocks are used throughout the document. Full command output may not be shown for the sake of brevity.*

#### Table 1: Terminology

| Term                      | Abbreviation | Description                                                  |
| :------------------------------------------------------------:| :------------:| ------------------------------------------------------------ |
|Advanced Error Reporting	|AER	|The PCIe AER driver is the extended PCI Express error reporting capability providing more robust error reporting. [(link)](https://docs.kernel.org/PCI/pcieaer-howto.html?highlight=aer)|
|Accelerator Functional Unit	|AFU	|Hardware Accelerator implemented in FPGA logic which offloads a computational operation for an application from the CPU to improve performance. Note: An AFU region is the part of the design where an AFU may reside. This AFU may or may not be a partial reconfiguration region.|
|Basic Building Block	|BBB|	Features within an AFU or part of an FPGA interface that can be reused across designs. These building blocks do not have stringent interface requirements like the FIM's AFU and host interface requires. All BBBs must have a (globally unique identifier) GUID.|
|Best Known Configuration	|BKC	|The software and hardware configuration Intel uses to verify the solution.|
|Board Management Controller|	BMC	|Supports features such as board power managment, flash management, configuration management, and board telemetry monitoring and protection. The majority of the BMC logic is in a separate component, such as a Max® 10 or Cyclone® 10 device; a small portion of the BMC known as the PMCI resides in the main Agilex® FPGA.
|Configuration and Status Register	|CSR	|The generic name for a register space which is accessed in order to interface with the module it resides in (e.g. AFU, BMC, various sub-systems and modules).|
|Data Parallel C++	|DPC++|	DPC++ is Intel’s implementation of the SYCL standard. It supports additional attributes and language extensions which ensure DCP++ (SYCL) is efficiently implanted on Intel hardware.
|Device Feature List	|DFL	| The DFL, which is implemented in RTL, consists of a self-describing data structure in PCI BAR space that allows the DFL driver to automatically load the drivers required for a given FPGA configuration. This concept is the foundation for the OFS software framework. [(link)](https://docs.kernel.org/fpga/dfl.html)|
|FPGA Interface Manager	|FIM|	Provides platform management, functionality, clocks, resets and standard interfaces to host and AFUs. The FIM resides in the static region of the FPGA and contains the FPGA Management Engine (FME) and I/O ring.|
|FPGA Management Engine	|FME	|Performs reconfiguration and other FPGA management functions. Each FPGA device only has one FME which is accessed through PF0.|
|Host Exerciser Module	|HEM	|Host exercisers are used to exercise and characterize the various host-FPGA interactions, including Memory Mapped Input/Output (MMIO), data transfer from host to FPGA, PR, host to FPGA memory, etc.|
|Input/Output Control|	IOCTL	|System calls used to manipulate underlying device parameters of special files.|
|Intel Virtualization Technology for Directed I/O	|Intel VT-d	|Extension of the VT-x and VT-I processor virtualization technologies which adds new support for I/O device virtualization.|
|Joint Test Action Group	|JTAG	| Refers to the IEEE 1149.1 JTAG standard; Another FPGA configuration methodology.|
|Memory Mapped Input/Output	|MMIO|	The memory space users may map and access both control registers and system memory buffers with accelerators.|
|Open FPGA Stack	|OFS|	OFS is a software and hardware infrastructure providing an efficient approach to develop a custom FPGA-based platform or workload using an Intel, 3rd party, or custom board. |
|Open Programmable Acceleration Engine Software Development Kit|	OPAE SDK|	The OPAE SDK is a software framework for managing and accessing programmable accelerators (FPGAs). It consists of a collection of libraries and tools to facilitate the development of software applications and accelerators. The OPAE SDK resides exclusively in user-space.|
|Platform Interface Manager	|PIM|	An interface manager that comprises two components: a configurable platform specific interface for board developers and a collection of shims that AFU developers can use to handle clock crossing, response sorting, buffering and different protocols.|
|Platform Management Controller Interface|	PMCI|	The portion of the BMC that resides in the Agilex® FPGA and allows the FPGA to communicate with the primary BMC component on the board.|
|Partial Reconfiguration	|PR	|The ability to dynamically reconfigure a portion of an FPGA while the remaining FPGA design continues to function. For OFS designs, the PR region is referred to as the pr_slot.|
|Port|	N/A	|When used in the context of the fpgainfo port command it represents the interfaces between the static FPGA fabric and the PR region containing the AFU.|
|Remote System Update|	RSU	|The process by which the host can remotely update images stored in flash through PCIe. This is done with the OPAE software command "fpgasupdate".|
|Secure Device Manager	|SDM|	The SDM is the point of entry to the FPGA for JTAG commands and interfaces, as well as for device configuration data (from flash, SD card, or through PCI Express* hard IP).|
|Static Region|	SR	|The portion of the FPGA design that cannot be dynamically reconfigured during run-time.|
|Single-Root Input-Output Virtualization|	SR-IOV	|Allows the isolation of PCI Express resources for manageability and performance.|
|SYCL	|SYCL|	SYCL (pronounced "sickle") is a royalty-free, cross-platform abstraction layer that enables code for heterogeneous and offload processors to be written using modern ISO C++ (at least C++ 17). It provides several features that make it well-suited for programming heterogeneous systems, allowing the same code to be used for CPUs, GPUs, FPGAs or any other hardware accelerator. SYCL was developed by the Khronos Group, a non-profit organization that develops open standards (including OpenCL) for graphics, compute, vision, and multimedia. SYCL is being used by a growing number of developers in a variety of industries, including automotive, aerospace, and consumer electronics.|
|Test Bench	|TB	|Testbench or Verification Environment is used to check the functional correctness of the Design Under Test (DUT) by generating and driving a predefined input sequence to a design, capturing the design output and comparing with-respect-to expected output.|
|Universal Verification Methodology	|UVM	|A modular, reusable, and scalable testbench structure via an API framework.  In the context of OFS, the UVM enviroment provides a system level simulation environment for your design.|
|Virtual Function Input/Output	|VFIO	|An Input-Output Memory Management Unit (IOMMU)/device agnostic framework for exposing direct device access to userspace. (link)|


### 1.3 Required Hardware for Installation

#### Table 2: Hardware BKC for OFS PCIe Attach targeting the ${{env.FTILE_DK_MODEL_L}}

The following table highlights the hardware which composes the Best Known Configuation (BKC) for the OFS ${{env.FTILE_DK_OFS_VER}} PCIe Attach release targeting ${{env.FTILE_DK_MODEL_L}}.

*Note: The Dell R750 server product line is known not to work with this release.*

| Component | Link |
| ----- | ----- |
| ${{env.FTILE_DK_BOARD}} | https://www.altera.com/products/devkit/po-3004/agilex-7-fpga-f-series-development-kit-2x-f-tile-agf023 |
| Altera Download Cable II (optional) | https://docs.altera.com/r/docs/683719/current/intel-fpga-download-cable-ii-user-guide|
| SuperMicro SYS-220HE-FTNR| https://www.supermicro.com/en/products/system/hyper/2u/sys-220he-ftnr |

In addition to the above, both OFS enabled development kit platforms require either an auxillary power cable for the 12 V-Auxiliary 2x4 PCIe* power connector, or the standalone AC Power Supply with associated 2x4 power connector. You must choose one of these modes to operate your device in.

A server ATX power cable will differ between vendors - review the pinout of the power connector on the [Agilex® 7 FPGA I-Series Development Kit User Guide](https://www.altera.com/products/devkit/po-3247/agilex-7-fpga-i-series-development-kit-2x-r-tile-and-1x-f-tile-rev-b) or [Agilex® 7 F-Series FPGA (Two F-Tiles) Development Kit User Guide](https://www.altera.com/products/devkit/po-3004/agilex-7-fpga-f-series-development-kit-2x-f-tile-agf023) as a reference for ordering. Although this is *not always the case*, often the standard 2x4 PCIe power connector that is required to enable a GPU in your server will also work for an FPGA-based development kit.

In addition, the server used to house either dev kit must meet the following guidelines:

- The server platform must be able to fit, power, and cool an [F-Series Dev Kit](https://docs.altera.com/r/docs/739942/current/agilextm-7-fpga-f-series-2-f-tiles-development-kit-user-guide/feature-summary) or [I-Series Dev Kit](https://docs.altera.com/r/docs/683288/current/agilextm-7-fpga-i-series-development-kit-user-guide/feature-summary) as described in their mechanical details
- The server should be able to run PCIe at Gen 4.0 speeds to properly test designs and demos

Both platforms ship with an embedded Altera Download Cable II on the rear of the device which will be used for device programming. An on-board micro-USB connector on the rear of the development kit provides the data to the Altera MAX® 10. This allows configuration of the FPGA using a USB cable directly connected to a PC running the Altera Quartus® Prime software without requiring the external download cable dongle. An external download cable dongle can also be used on J10 to configure the FPGA, although both cannot be used at the same time.

## 2.0 Server Settings

### 2.1 BIOS Settings

These are the host BIOS settings known to work with the either dev kit. Information about the server's currently loaded firmware and BIOS settings can be found through its remote access controller, or by manually entering the BIOS by hitting a specific key during power on. Your specific server platform will include instructions on proper BIOS configuration and should be followed when altering settings.

- PCIe slot width **must** be set to your design's width (1x16, 2x8)
- PCIe slot generation **must** be set to your design's supported generation (4, 5)
- PCIe slot must have iommu enabled
- Intel VT for Directed I/O (VT-d) must be enabled

*Note: Using 'auto' for PCIe training in the BIOS can potentially cause enumeration issues. It is always recommended to manually set your PCIe slot bifurcation settings to exactly match those for your design.*

### 2.2 Server Fan Speed

The recommended fan speed setting is to use the 100% preset. If using a different server model, refer to that server’s user guide for instructions on changing fan speed. The following steps will help users on the SuperMicro platform.

1. Log in to the SuperMicro server BMC. (This requires an Ethernet cable to be attached to an open port on the server labelled “IPMI”.)
2. During boot the BMC’s login IP will be presented on the screen. Open this IP address in a browser and enter your login credentials. The default username is ADMIN, and the default password has been printed on the service tag that pulls out from the front of the server case.
3. On the left menu select **System** -> **Component Info**, select the **Fan** tab, under **Advanced Settings** click the circle next to **Full Speed**.

## 3.0 Development Kit Installation

### 3.1 Preparing the ${{env.FTILE_DK_MODEL_L}} for Installation into a Server

Light pipes located on the top of the QSFP cages for the F-Series Dev Kit may or may not cause physical fit issues for some server platforms. If you run into any issues during installation you may remove the light pipes:

1. The DK-DEV-AGF027F1ES (or it is called the F - tile Dev Kit, or FM86 Dev Kit) has LED light pipes on top of the QSFP cages.

    ![ftile_qsfp_light_pipe](/${{env.OFS_mkdocs_release}}/hw/common/board_installation/devkit_board_installation/images/ftile_qsfp_light_pipe.png)
    
    These light pipes interfere with the server PCIe slot faceplate.
    ![ftile_qsfp_light_pipe_interference_r750](/${{env.OFS_mkdocs_release}}/hw/common/board_installation/devkit_board_installation/images/ftile_qsfp_light_pipe_interference_r750.png)

2. The light pipes can be easily removed by prying them off using a small screwdriver for leverage, then pushing the light pipes back to remove the retaining clips from the QSFP cage.
        
    ![ftile_qsfp_light_pipe_removal_part1](/${{env.OFS_mkdocs_release}}/hw/common/board_installation/devkit_board_installation/images/ftile_qsfp_light_pipe_removal_part1.png)
    
    ![ftile_qsfp_light_pipe_removal_part2](/${{env.OFS_mkdocs_release}}/hw/common/board_installation/devkit_board_installation/images/ftile_qsfp_light_pipe_removal_part2.png)
    
    ![ftile_qsfp_light_pipe_removal_part3](/${{env.OFS_mkdocs_release}}/hw/common/board_installation/devkit_board_installation/images/ftile_qsfp_light_pipe_removal_part3.png)

### 3.2 Default Switch Settings

Double check that your development kit switch settings match those listed as the default positions in the user guide prior to installation. An F Tile Dev Kit is used as an example in this section.

1. Board switch definitions can be found in the [Agilex® 7 F-Series FPGA (Two F-Tiles) Development Kit User Guide](https://docs.altera.com/r/docs/739942/current/agilextm-7-fpga-f-series-2-f-tiles-development-kit-user-guide/switch-description) or [Agilex® 7 FPGA I-Series Development Kit User Guide](https://docs.altera.com/r/docs/683288/current/agilextm-7-fpga-i-series-development-kit-user-guide/default-settings).

    ![ftile_board_switches_diagram](images/ftile_board_switches_diagram.png)
    
    See the image below for SW1, SW4 and SW3.
    
    ![](/${{env.OFS_mkdocs_release}}/hw/common/board_installation/devkit_board_installation/images/ftile_board_switches_picture.png)
    
    Before inserting into a server, set SW5 to 'ON'.
    
    ![ftile_board_sw5_on](/${{env.OFS_mkdocs_release}}/hw/common/board_installation/devkit_board_installation/images/ftile_board_sw5_on.png)

2. Below shows an F-Series Dev Kit installed into a PCIe riser with the light pipes removed.
    
    ![ftile_final_installation_r750](/${{env.OFS_mkdocs_release}}/hw/common/board_installation/devkit_board_installation/images/ftile_final_installation_r750.png)

### 3.3 Physical Installation Procedure

The following instructions will help ensure safe installation of the Agilex® 7 FPGA F-Series Development Kit (2x F-Tile) and Agilex® 7 FPGA I-Series Development Kit (2x R-Tile and 1xF-Tile) into a supported server platform. Safety and Regulatory information can be found under the product page for either development kit. It is assumed you have previously removed the light pipes mounted above the F-Series Dev Kit's QSFP cages before attempting to slot into a server mounted riser if they are an issue.

1. Position the board over the selected connector on the motherboard
2. Press down gently and firmly seat the card in a PCIe slot. Depending on the server model being used, you may need to secure a retention screw or rotate retention clips over the development kit's faceplate.
3. Do not bend the card while inserting in a slot. Do not apply too much pressure while inserting.
4. Plug a standard 2x4 auxiliary power cord available from the server's ATX power supply or from the riser itself to the respective matching power connected on the board (J11). Both the PCIe slot and auxiliary PCIe power cable are required to power the entire board.

### 3.4 JTAG Setup

Both Development Kits have an on-board FPGA Download Cable II module which is used to program the FPGA via JTAG. Perform the following steps to establish a JTAG connection:

Pre-requisites:

* This walkthrough requires an OFS Agilex® PCIe Attach deployment environment. Refer to the [Software Installation Guide: OFS on Red Hat Enterprise Linux](https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/sw_installation/pcie_attach/sw_install_pcie_attach) for instructions on setting up a deployment environment.

* This walkthrough requires a workstation with ${{env.FTILE_DK_QUARTUS_PRO_VER_L}} tools installed, specifically the `jtagconfig` tool.

Steps:

1. Refer to the following figure for Steps 2 and 3.

  ![agilex_ftile_dev_kit](/${{env.OFS_mkdocs_release}}/hw/common/board_installation/devkit_board_installation/images/agilex_ftile_dev_kit.png)

2. Locate Single DIP Switch **SW2** and 4-position DIP switch **SW3** on the ${{env.FTILE_DK_MODEL}}. These switches control the JTAG setup for the board. Ensure that both **SW2** and **SW3.3** are set to `ON`.

3. Locate the **J10** Micro-USB port on the ${{env.FTILE_DK_MODEL}}. Connect a Micro-USB to USB-A cable between the **J10** port and the workstation that has Quartus Prime Pro tools installed.

4. Use the `jtagconfig` tool to check that the JTAG chain contains the ${{env.FTILE_DK_MPN}} device.

    ```bash
    <QUARTUS_INSTALL_DIR>/${{env.FTILE_DK_QUARTUS_PRO_VER_S}}/quartus/bin/jtagconfig
    ```

    Example expected output:

    ```bash
    1) Agilex® F-Series FPGA Dev Kit [1-6]
    0343B0DD   AGFB027R24C(.|R2|R0)/..
    020D10DD   VTAP10
    ```

This concludes the walkthrough for establishing a JTAG connection on the ${{env.FTILE_DK_MODEL}}.



[Open FPGA Stack (OFS) Collateral Site]: https://ofs.github.io/${{env.OFS_mkdocs_release}}
[OFS Welcome Page]: https://ofs.github.io/${{env.OFS_mkdocs_release}}
[OFS Collateral for Agilex® 7 FPGA PCIe Attach Reference FIM]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/doc_modules/contents_agx7_pcie_attach
[OFS Collateral for Stratix® 10 FPGA PCIe Attach Reference FIM]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/doc_modules/contents_s10_pcie_attach
[OFS Collateral for Agilex® SoC Attach Reference FIM]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/doc_modules/contents_agx7_soc_attach


[Automated Evaluation User Guide: OFS for Agilex® 7 PCIe Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/user_guides/ug_eval_script_ofs_agx7_pcie_attach/ug_eval_script_ofs_agx7_pcie_attach/
[Automated Evaluation User Guide: OFS for Stratix® 10 PCIe Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/d5005/user_guides/ug_eval_ofs_d5005/ug_eval_script_ofs_d5005/
[Automated Evaluation User Guide: OFS for Agilex® 7 SoC Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/user_guides/ug_eval_ofs/ug_eval_script_ofs_f2000x/


[Board Installation Guide: OFS for Acceleration Development Platforms]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/board_installation/adp_board_installation/adp_board_installation_guidelines
[Board Installation Guide: OFS for Agilex® 7 PCIe Attach Development Kits]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/board_installation/devkit_board_installation/devkit_board_installation_guidelines
[Board Installation Guide: OFS for Agilex® 5 PCIe Attach Development Kits]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/board_installation/devkit_board_installation/devkit_board_installation_guidelines
[Board Installation Guide: OFS For Agilex® 7 SoC Attach IPU F2000X-PL]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/board_installation/f2000x_board_installation/f2000x_board_installation


[Software Installation Guide: OFS on Red Hat Enterprise Linux]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/sw_installation/pcie_attach/sw_install_pcie_attach
[Software Installation Guide: OFS on Ubuntu]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/sw_installation/soc_attach/sw_install_soc_attach
[Software Installation Guide: OFS for Agilex® 7 SoC Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/sw_installation/soc_attach/sw_install_soc_attach


[Getting Started Guide: OFS for Agilex® 7 PCIe Attach FPGAs (I-Series Development Kit (2xR-Tile, 1xF-Tile))]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/iseries_devkit/user_guides/ug_qs_ofs_iseries/ug_qs_ofs_iseries/
[Getting Started Guide: OFS for Agilex® 7 PCIe Attach FPGAs (F-Series Development Kit (2xF-Tile))]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/ftile_devkit/user_guides/ug_qs_ofs_ftile/ug_qs_ofs_ftile/
[Getting Started Guide: OFS for Agilex® 7 PCIe Attach FPGAs (Silicom FPGA SmartNIC N6010/N6011)]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/n6001/user_guides/ug_qs_ofs_n6001/ug_qs_ofs_n6001/
[Getting Started Guide: OFS for Stratix 10® FPGA PCIe Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/d5005/user_guides/ug_qs_ofs_d5005/ug_qs_ofs_d5005/
[Getting Started Guide: OFS for Agilex® 7 SoC Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/user_guides/ug_qs_ofs_f2000x/ug_qs_ofs_f2000x/


[Shell Technical Reference Manual: OFS for Agilex® 7 PCIe Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/n6001/reference_manuals/ofs_fim/mnl_fim_ofs_n6001/
[Shell Technical Reference Manual: OFS for Stratix® 10 PCIe Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/d5005/reference_manuals/ofs_fim/mnl_fim_ofs_d5005/
[Shell Technical Reference Manual: OFS for Agilex® 7 SoC Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/reference_manuals/ofs_fim/mnl_fim_ofs/


[Shell Developer Guide: OFS for Agilex® 7 PCIe Attach (2xR-tile, F-tile) FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/iseries_devkit/dev_guides/fim_dev/ug_ofs_iseries_dk_fim_dev/
[Shell Developer Guide: OFS for Agilex® 7 PCIe Attach (2xF-tile) FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/ftile_devkit/dev_guides/fim_dev/ug_ofs_ftile_dk_fim_dev/
[Shell Developer Guide: OFS for Agilex® 7 PCIe Attach (P-tile, E-tile) FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/n6001/dev_guides/fim_dev/ug_dev_fim_ofs_n6001/
[Shell Developer Guide: OFS for Agilex® 5 PCIe Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/n6001/dev_guides/fim_dev/ug_dev_fim_ofs_n6001/
[Shell Developer Guide: OFS for Stratix® 10 PCIe Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/d5005/dev_guides/fim_dev/ug_dev_fim_ofs_d5005/
[Shell Developer Guide: OFS for Agilex® 7 SoC Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/


[Workload Developer Guide: OFS for Agilex® 7 PCIe Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/user_guides/afu_dev/ug_dev_afu_ofs_agx7_pcie_attach/ug_dev_afu_ofs_agx7_pcie_attach/
[Workload Developer Guide: OFS for Agilex® 5 PCIe Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/agx5/dev_guides/afu_dev/ug_dev_afu_ofs_agx5/
[Workload Developer Guide: OFS for Stratix® 10 PCIe Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/d5005/dev_guides/afu_dev/ug_dev_afu_d5005/
[Workload Developer Guide: OFS for Agilex® 7 SoC Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/afu_dev/ug_dev_afu_ofs_f2000x/


[oneAPI Accelerator Support Package (ASP): Getting Started User Guide]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/user_guides/oneapi_asp/ug_oneapi_asp/
[oneAPI Accelerator Support Package(ASP) Reference Manual: Open FPGA Stack]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/reference_manual/oneapi_asp/oneapi_asp_ref_mnl/


[UVM Simulation User Guide: OFS for Agilex® 7 PCIe Attach]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/user_guides/ug_sim_ofs_agx7_pcie_attach/ug_sim_ofs_agx7_pcie_attach/
[UVM Simulation User Guide: OFS for Stratix® 10 PCIe Attach]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/d5005/user_guides/ug_sim_ofs_d5005/ug_sim_ofs_d5005/
[UVM Simulation User Guide: OFS for Agilex® 7 SoC Attach]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/user_guides/ug_sim_ofs/ug_sim_ofs/


[FPGA Developer Journey Guide: Open FPGA Stack]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/user_guides/ug_fpga_developer/ug_fpga_developer/ 
[PIM Based AFU Developer Guide]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/user_guides/afu_dev/ug_dev_pim_based_afu/ug_dev_pim_based_afu/
[AFU Simulation Environment User Guide]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/user_guides/afu_dev/ug_dev_afu_sim_env/ug_dev_afu_sim_env/
[AFU Host Software Developer Guide]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/user_guides/afu_dev/ug_dev_afu_host_software/ug_dev_afu_host_software/
[Docker User Guide: Open FPGA Stack]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/user_guides/ug_docker/ug_docker/
[KVM User Guide: Open FPGA Stack]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/user_guides/ug_kvm/ug_kvm/
[Hard Processor System Software Developer Guide: OFS for Agilex® FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/n6001/dev_guides/hps_dev/hps_developer_ug/
[Software Reference Manual: Open FPGA Stack]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/reference_manual/ofs_sw/mnl_sw_ofs/
[Troubleshooting Guide for OFS Agilex® 7 PCIe Attach FPGAs]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/common/user_guides/ug_troubleshoot/ug_agx7_troubleshoot/


[OFS repository - linux-dfl]: https://github.com/OFS/linux-dfl
[OFS repository - linux-dfl - wiki page]: https://github.com/OFS/linux-dfl/wiki
[OPAE SDK repository]: https://github.com/OFS/opae-sdk
[OFS Site]: https://ofs.github.io
[examples-afu]: https://github.com/OFS/examples-afu.git


[OPAE SDK]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/sw/fpga_api/quick_start/readme/
[OFS DFL kernel driver]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/sw/fpga_api/quick_start/readme/#build-the-opae-linux-device-drivers-from-the-source


[Connecting an AFU to a Platform using PIM]: https://github.com/OPAE/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_AFU_interface.md
[PIM Tutorial]: https://github.com/OFS/examples-afu/tree/main/tutorial/afu_types/01_pim_ifc
[Non-PIM AFU Development]: https://github.com/OFS/examples-afu/tree/main/tutorial/afu_types/03_afu_main
[Multi-PCIe Link AFUs]: https://github.com/OFS/examples-afu/tree/main/tutorial/afu_types/04_multi_link
[VChan Muxed AFUs]:  https://github.com/OFS/examples-afu/tree/main/tutorial/afu_types/05_pim_vchan
[PIM AFU Interface]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_AFU_interface.md
[PIM Board Vendors]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_board_vendors.md
[PIM Core Concepts]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_core_concepts.md
[PIM IFC Host Channel]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_ifc_host_channel.md
[PIM IFC Local Memory]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_ifc_local_mem.md
[base_ifcs]: https://github.com/OFS/ofs-platform-afu-bbb/tree/master/plat_if_develop/ofs_plat_if/src/rtl/base_ifcs
[ifcs_classes]: https://github.com/OFS/ofs-platform-afu-bbb/tree/master/plat_if_develop/ofs_plat_if/src/rtl/ifc_classes
[utils]: https://github.com/OFS/ofs-platform-afu-bbb/tree/master/plat_if_develop/ofs_plat_if/src/rtl/utils
[Device Feature List Overview]: https://github.com/OFS/linux-dfl/blob/fpga-ofs-dev/Documentation/fpga/dfl.rst#device-feature-list-dfl-overview
[example AFUs]: https://github.com/OFS/examples-afu.git
[examples AFU]: https://github.com/OFS/examples-afu.git


[Token authentication requirements for Git operations]: https://github.blog/2020-12-15-token-authentication-requirements-for-git-operations
[4.0 OPAE Software Development Kit]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/n6001/user_guides/ug_qs_ofs_n6001/ug_qs_ofs_n6001/#40-opae-software-development-kit
[6.2 Installing the OPAE SDK On the Host]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/user_guides/ug_qs_ofs_f2000x/ug_qs_ofs_f2000x/#62-installing-the-opae-sdk-on-the-host

[Pin-Out Files for Altera FPGAs]: https://www.altera.com/developers/device-resources/pinouts

[Signal Tap Logic Analyzer: Introduction & Getting Started]: https://docs.altera.com/r/docs/683819/26.1/quartus-prime-pro-edition-user-guide/signal-tap-logic-analyzer-introduction
[Quartus Pro Prime Download]: http://www.altera.com/download

[Red Hat Linux]: https://access.redhat.com/downloads/content/479/ver=/rhel---9/9.4/x86_64/product-software
[OFS GitHub Docker]: https://github.com/OFS/ofs.github.io/tree/main/docs/hw/common/user_guides/ug_docker

[Security User Guide: Open FPGA Stack]: https://github.com/otcshare/ofs-bmc/blob/main/docs/user_guides/security/ug-pac-security.md

[Device Feature List Feature IDs]: https://github.com/OFS/dfl-feature-id/blob/main/dfl-feature-ids.rst

[OFS 2024.1 F2000X-PL Release Notes]: https://github.com/OFS/ofs-f2000x-pl/releases/tag/${{env.OFS_mkdocs_release}}

[AXI Streaming IP for PCI Express User Guide]: https://docs.altera.com/r/docs/790711/26.1/axi-streaming-ip-for-pci-express-user-guide/introduction

[PIM Core Concepts]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_core_concepts.md

