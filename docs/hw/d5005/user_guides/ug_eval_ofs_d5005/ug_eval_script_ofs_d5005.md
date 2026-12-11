# Platform Evaluation Script: Open FPGA Stack for Stratix 10 FPGA

| Term     | Description                                                  |
| -------- | ------------------------------------------------------------ |
| AER | Advanced Error Reporting, The PCIe AER driver is the extended PCI Express error reporting capability providing more robust error reporting. |
| AFU      | Accelerator Functional Unit, Hardware Accelerator implemented in FPGA logic which offloads a computational operation for an application from the CPU to improve performance. Note: An AFU region is the part of the design where an AFU may reside. This AFU may or may not be a partial reconfiguration region |
| BBB | Basic Building Block, Features within an AFU or part of an FPGA interface that can be reused across designs. These building blocks do not have stringent interface requirements like the FIM's AFU and host interface requires. All BBBs must have a (globally unique identifier) GUID. |
| BKC      | Best Known Configuration, The exact hardware configuration Intel has optimized and validated the solution against. |
| BMC      | Board Management Controller, Acts as the Root of Trust (RoT) on the Intel FPGA PAC platform. Supports features such as power sequence management and board monitoring through on-board sensors. |
| CSR | Command/status registers (CSR) and software interface, OFS uses a defined set of CSR's to expose the functionality of the FPGA to the host software. |
| DFL      | Device Feature List, A concept inherited from OFS. The DFL drivers provide support for FPGA devices that are designed to support the Device Feature List. The DFL, which is implemented in RTL, consists of a self-describing data structure in PCI BAR space that allows the DFL driver to automatically load the drivers required for a given FPGA configuration. |
| FIM      | FPGA Interface Manager, Provides platform management, functionality, clocks, resets and standard interfaces to host and AFUs. The FIM resides in the static region of the FPGA and contains the FPGA Management Engine (FME) and I/O ring. |
| FME      | FPGA Management Engine, Provides a way to manage the platform and enable acceleration functions on the platform. |
| HEM      | Host Exerciser Module, Host exercisers are used to exercise and characterize the various host-FPGA interactions, including Memory Mapped Input/Output (MMIO), data transfer from host to FPGA, PR, host to FPGA memory, etc. |
| Intel FPGA PAC D5005 | Intel FPGA Programmable Acceleration Card D5005, A high performance PCI Express (PCIe)-based FPGA acceleration card for data centers. This card is the target platform for the initial OFS release. |
| Intel VT-d | Intel Virtualization Technology for Directed I/O, Extension of the VT-x and VT-I processor virtualization technologies which adds new support for I/O device virtualization. |
| IOCTL | Input/Output Control, System calls used to manipulate underlying device parameters of special files. |
| JTAG     | Joint Test Action Group, Refers to the IEEE 1149.1 JTAG standard; Another FPGA configuration methodology. |
| MMIO | Memory Mapped Input/Output, Users may map and access both control registers and system memory buffers with accelerators. |
| OFS      | Open FPGA Stack, A modular collection of hardware platform components, open source software, and broad ecosystem support that provides a standard and scalable model for AFU and software developers to optimize and reuse their designs. |
| OPAE SDK | Open Programmable Acceleration Engine Software Development Kit, A collection of libraries and tools to facilitate the development of software applications and accelerators using OPAE. |
| PAC | Programmable Acceleration Card: FPGA based Accelerator card |
| PIM      | Platform Interface Manager, An interface manager that comprises two components: a configurable platform specific interface for board developers and a collection of shims that AFU developers can use to handle clock crossing, response sorting, buffering and different protocols. |
| PR       | Partial Reconfiguration, The ability to dynamically reconfigure a portion of an FPGA while the remaining FPGA design continues to function. In the context of Intel FPGA PAC, a PR bitstream refers to an Intel FPGA PAC AFU. Refer to [Partial Reconfiguration](https://www.altera.com/products/software-tools/quartus-prime/partial-reconfiguration) support page. |
| RSU      | Remote System Update, A Remote System Update operation sends an instruction to the Intel FPGA PAC D5005 device that triggers a power cycle of the card only, forcing reconfiguration. |
| SR-IOV | Single-Root Input-Output Virtualization, Allows the isolation of PCI Express resources for manageability and performance. |
| TB | Testbench, Testbench or Verification Environment is used to check the functional correctness of the Design Under Test (DUT) by generating and driving a predefined input sequence to a design, capturing the design output and comparing with-respect-to expected output. |
| UVM | Universal Verification Methodology, A modular, reusable, and scalable testbench structure via an API framework. |
| VFIO | Virtual Function Input/Output, An IOMMU/device agnostic framework for exposing direct device access to userspace. | 

## **1 Overview**


### **1.1 About this Document**


This document serves as a set-up and user guide for the checkout and evaluation of an ${{env.D5005_BOARD}} development platform using Open FPGA Stack (OFS). After reviewing the document, you will be able to:

-   Set-up and modify the script to your environment

-   Compile and simulate an OFS reference design

-   Run hardware and software tests to evaluate the complete OFS flow

#### 1.2 Table : Software Version Summary

| Component | Version |  Description |
| --------- | ------- | -------|
| FPGA Platform | [${{env.D5005_BOARD}}](https://www.mouser.com/en/ProductDetail/Altera/BD-ACD-D5005-1?qs=BJlw7L4Cy78sMIB68zPdIA%3D%3D) | Stratix 10 platform you can use for your custom board development |
| OFS FIM Source Code| [Branch: ${{env.D5005_OFS_FIM_REPO}}](${{env.D5005_OFS_FIM_REPO_URL}}/tree/${{env.D5005_OFS_FIM_BRANCH}}), [Tag: ${{env.D5005_OFS_FIM_TAG}}](${{env.D5005_OFS_FIM_TAG_PAGE_URL}}) | OFS Shell RTL for Stratix 10 FPGA (targeting ${{env.D5005_BOARD}}) |
| OFS FIM Common| [Branch: ${{env.D5005_OFS_COMMON_TAG}}](https://github.com/OFS/ofs-fim-common), [Tag: ${{env.D5005_OFS_COMMON_TAG}}](${{env.D5005_OFS_COMMON_RELEASE_URL}}) | Common RTL across all OFS-based platforms |
| AFU Examples| [Branch: examples-afu](https://github.com/OFS/examples-afu) , [Tag: ofs-examples-${{env.D5005_EXAMPLES_AFU_TAG}}](https://github.com/OFS/examples-afu/releases/tag/${{env.D5005_EXAMPLES_AFU_TAG}}) | Tutorials and simple examples for the Accelerator Functional Unit region (workload region)|
| OPAE SDK | [Branch: ${{env.D5005_OPAE_TAG}}](${{env.D5005_OPAE_SDK_REPO_URL}}/tree/${{env.D5005_OPAE_TAG}}), [Tag: ${{env.D5005_OPAE_TAG}}](${{env.D5005_OPAE_SDK_TAG_URL}}) | Open Programmable Acceleration Engine Software Development Kit |
| Kernel Drivers | [Branch: ${{env.D5005_KERNEL_TAG}}](https://github.com/OFS/linux-dfl/tree/${{env.D5005_KERNEL_TAG}}), [Tag: ${{env.D5005_KERNEL_TAG}}](https://github.com/OFS/linux-dfl/releases/tag/${{env.D5005_KERNEL_TAG}}) | OFS specific kernel drivers|
| OPAE Simulation| [Branch: opae-sim](https://github.com/OFS/opae-sim), [Tag: ${{env.D5005_OPAE_TAG}}](https://github.com/OFS/opae-sim/releases/tag/${{env.D5005_OPAE_SIM_TAG}}) | Accelerator Simulation Environment for hardware/software co-simulation of your AFU (workload)|
| Quartus Prime Pro Edition Design Software | ${{env.D5005_QUARTUS_PRO_VER_S}} [Quartus® Prime Pro Edition Linux](https://www.altera.com/downloads) | Software tool for FPGA Development|
| Operating System | [${{env.D5005_HOST_OS_S}}](https://access.redhat.com/downloads/content/479/ver=/rhel---8/8.2/x86_64/product-software) |  Operating system on which this script has been tested |

A download page containing the release and already-compiled FIM binary artifacts that you can use for immediate evaluation on the ${{env.D5005_BOARD}} can be found on the [OFS ${{env.D5005_OFS_VER}}](https://github.com/OFS/${{env.D5005_OFS_FIM_REPO}}/releases/tag/${{env.D5005_OFS_FIM_TAG}}) official release drop on GitHub.

<br>

| Term     | Description                                                  |
| -------- | ------------------------------------------------------------ |
| AER | Advanced Error Reporting, The PCIe AER driver is the extended PCI Express error reporting capability providing more robust error reporting. |
| AFU      | Accelerator Functional Unit, Hardware Accelerator implemented in FPGA logic which offloads a computational operation for an application from the CPU to improve performance. Note: An AFU region is the part of the design where an AFU may reside. This AFU may or may not be a partial reconfiguration region |
| BBB | Basic Building Block, Features within an AFU or part of an FPGA interface that can be reused across designs. These building blocks do not have stringent interface requirements like the FIM's AFU and host interface requires. All BBBs must have a (globally unique identifier) GUID. |
| BKC      | Best Known Configuration, The exact hardware configuration Intel has optimized and validated the solution against. |
| BMC      | Board Management Controller, Acts as the Root of Trust (RoT) on the Intel FPGA PAC platform. Supports features such as power sequence management and board monitoring through on-board sensors. |
| CSR | Command/status registers (CSR) and software interface, OFS uses a defined set of CSR's to expose the functionality of the FPGA to the host software. |
| DFL      | Device Feature List, A concept inherited from OFS. The DFL drivers provide support for FPGA devices that are designed to support the Device Feature List. The DFL, which is implemented in RTL, consists of a self-describing data structure in PCI BAR space that allows the DFL driver to automatically load the drivers required for a given FPGA configuration. |
| FIM      | FPGA Interface Manager, Provides platform management, functionality, clocks, resets and standard interfaces to host and AFUs. The FIM resides in the static region of the FPGA and contains the FPGA Management Engine (FME) and I/O ring. |
| FME      | FPGA Management Engine, Provides a way to manage the platform and enable acceleration functions on the platform. |
| HEM      | Host Exerciser Module, Host exercisers are used to exercise and characterize the various host-FPGA interactions, including Memory Mapped Input/Output (MMIO), data transfer from host to FPGA, PR, host to FPGA memory, etc. |
| Intel FPGA PAC D5005 | Intel FPGA Programmable Acceleration Card D5005, A high performance PCI Express (PCIe)-based FPGA acceleration card for data centers. This card is the target platform for the initial OFS release. |
| Intel VT-d | Intel Virtualization Technology for Directed I/O, Extension of the VT-x and VT-I processor virtualization technologies which adds new support for I/O device virtualization. |
| IOCTL | Input/Output Control, System calls used to manipulate underlying device parameters of special files. |
| JTAG     | Joint Test Action Group, Refers to the IEEE 1149.1 JTAG standard; Another FPGA configuration methodology. |
| MMIO | Memory Mapped Input/Output, Users may map and access both control registers and system memory buffers with accelerators. |
| OFS      | Open FPGA Stack, A modular collection of hardware platform components, open source software, and broad ecosystem support that provides a standard and scalable model for AFU and software developers to optimize and reuse their designs. |
| OPAE SDK | Open Programmable Acceleration Engine Software Development Kit, A collection of libraries and tools to facilitate the development of software applications and accelerators using OPAE. |
| PAC | Programmable Acceleration Card: FPGA based Accelerator card |
| PIM      | Platform Interface Manager, An interface manager that comprises two components: a configurable platform specific interface for board developers and a collection of shims that AFU developers can use to handle clock crossing, response sorting, buffering and different protocols. |
| PR       | Partial Reconfiguration, The ability to dynamically reconfigure a portion of an FPGA while the remaining FPGA design continues to function. In the context of Intel FPGA PAC, a PR bitstream refers to an Intel FPGA PAC AFU. Refer to [Partial Reconfiguration](https://www.altera.com/products/software-tools/quartus-prime/partial-reconfiguration) support page. |
| RSU      | Remote System Update, A Remote System Update operation sends an instruction to the Intel FPGA PAC D5005 device that triggers a power cycle of the card only, forcing reconfiguration. |
| SR-IOV | Single-Root Input-Output Virtualization, Allows the isolation of PCI Express resources for manageability and performance. |
| TB | Testbench, Testbench or Verification Environment is used to check the functional correctness of the Design Under Test (DUT) by generating and driving a predefined input sequence to a design, capturing the design output and comparing with-respect-to expected output. |
| UVM | Universal Verification Methodology, A modular, reusable, and scalable testbench structure via an API framework. |
| VFIO | Virtual Function Input/Output, An IOMMU/device agnostic framework for exposing direct device access to userspace. | 

## **2 Introduction to OFS Evaluation Script**


By following the setup steps and using the OFS evaluation script you can quickly evaluate many features that the OFS framework provides and also leverage this script for your own development.  

### **2.1 Pre-Requisites**


This script uses the following set of software tools which should be installed using the directory structure below. Tool versions can vary.

* Quartus<sup>&reg;</sup> Prime Pro Software : The software can be downloaded [here](https://www.altera.com/downloads). For details on installation of required patches and quartus installation, refer to section 4.1 of the [Shell Developer Guide: OFS for Stratix® 10 PCIe Attach FPGAs](https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/d5005/dev_guides/fim_dev/ug_dev_fim_ofs_d5005/). 
* Synopsys<sup>&reg;</sup> VCS Simulator : The simulator can be downloaded in the Synopsys page [here](https://www.synopsys.com/verification/simulation/vcs.html)
* Siemens<sup>&reg;</sup> Questa<sup>&reg;</sup> Simulator : The simulator can be downloaded in the Siemens page [here](https://eda.sw.siemens.com/en-US/ic/questa/simulation/advanced-simulator/)

**Figure 2-1 Folder Hierarchy for Software Tools**

![](images/ofs_d5005_tools_menu.png)



1. Download tar(scripts_ofs-2024.1-1_external.tar.gz) from the assets tab of the [release page](https://github.com/OFS/ofs-d5005/releases)
2. Untar to folder using the following command

    ```bash
     tar -xvf scripts_ofs-2024.1-1_external.tar.gz
    ```
 
3. The folder structure containing the clone script (ofs-clone_repositories.sh) and evaluation script (ofs_d5005_eval.sh) is as shown in the figure 2-2

    **Figure 2-2 Directory Structure for the clone script**
    
    ```bash
        ## ofs_scripts
        ##      -> host_chan_mmio.stp
        ##      -> ofs_d5005_eval.sh
        ##      -> README_ofs_d5005_eval.txt
        ## ofs-clone_repositories.sh
    ```

4. Open the clone script ofs-clone_repositories.sh in any text editor
5. Please enter the location of your proxy server to allow access to external internet to build software packages. (lines 6-8)
   
    Note: Failing to add proxy server will prevent cloning of repositories and the user will be unable to build the OFS framework.
        
    ```bash
        export http_proxy=<user_proxy>
        export https_proxy=<user_proxy>
        export no_proxy=<user_proxy> 
    ```
   
6. Please enter the license file locations (lines 11-13) for the following tool variables

    ```bash
        export LM_LICENSE_FILE=<user_license>
        export DW_LICENSE_FILE=<user_license>
        export SNPSLMD_LICENSE_FILE=<user_license>
    ```

7. Add the name of the directory where you want the platform repositories to be cloned (line 19)

    ```bash
    export OFS_RELEASE=ofs-2024.1-1
    ```

8. After setting the required variables, source the clone script based on which platform you want to test

    ```bash
    source ofs-clone_repositories.sh
    ```

9.  The script ofs-clone_repositories.sh has different platforms to choose from the menu to clone as shown in the figure 2-3.
        
    **Figure 2-3 Directory Structure for OFS Project**
    
    ![](images/ofs_clone_menu.png)

10. Once the repositories are cloned, navigate to the directory where you cloned

    ```bash
    cd ofs-2024.1-1
    ```
    
11.  After cloning, the OFS repositories cloned will look as per Figure 2-4.

    
    **Figure 2-4 Directory Structure for OFS Project**
    
    ```bash
    ## ${{env.D5005_OFS_FIM_RELEASE}}
    ##  d5005(OFS platform)
    ##   -> examples-afu
    ##   -> ofs-d5005
    ##   -> oneapi-asp
    ##   -> oneAPI-samples
    ##   -> opae-sim
    ##   -> opae-sdk
    ##   -> linux-dfl
    ##   -> ofs_d5005_eval.sh
    ##   -> README_ofs_d5005_eval.txt
    ##   -> host_chan_mmio.stp
    ```

12. Once the repositories are cloned, in the platform specific evaluation script, for e.g., in ofs_d5005_eval.sh, please follow the instructions below which explains which line numbers to change to adapt this script to the user environment. 

    a)  Set-Up Proxy Server (lines 67-69)
    
    Please enter the location of your proxy server to allow access to external internet to build software packages.
    
    ```bash
        export http_proxy=<user_proxy>
        export https_proxy=<user_proxy>
        export no_proxy=<user_proxy>
    ```

    b) Tools Location (line 87, 88, 89, 90)
    
    Set Location of Quartus, Synopsys, Questasim and oneAPI Tools
    
    ```bash
        export QUARTUS_TOOLS_LOCATION=/home
        export SYNOPSYS_TOOLS_LOCATION=/home
        export QUESTASIM_TOOLS_LOCATION=/home
        export ONEAPI_TOOLS_LOCATION=/opt
    ```
    
    In the example above /home is used as the base location of Quartus, Synopsys and Questasim tools, /opt is used for the oneAPI tools 
    
    c) PCIe (Bus Number)
    
    The Bus number must be entered by the user after installing the hardware in the chosen server, in the example below "b1" is the Bus Number for a single card as defined in the evaluation script.
    
    ```bash
        export OFS_CARD0_BUS_NUMBER=b1
    ```
    
    The evaluation script uses the bus number as an identifier to interrogate the card. The command below will identify the accelerator card plugged into a server. 

    ```bash
    lspci | grep acc
    
    b1:00.0 Processing accelerators: Intel Corporation Device bcce (rev 01)
    b1:00.1 Processing accelerators: Intel Corporation Device bcce
    b1:00.2 Processing accelerators: Intel Corporation Device bcce
    b1:00.3 Processing accelerators: Red Hat, Inc. Virtio network device
    b1:00.4 Processing accelerators: Intel Corporation Device bcce
    ```
    
    The result identifies the card as being assigned "b1" as the bus number so the entry in the script changes to
    
    ```bash
        export OFS_CARD0_BUS_NUMBER=b1
    ```
    
    The user can also run the following command on the ofs_d5005_eval.sh script to automatically change the bus number to b1 in the ofs_d5005_eval.sh script.
    
    ```bash
    grep -rli 'b1' * | xargs -i@ sed -i 'b1' @
    ```
    
    if the bus number is 85 for example 
    
    ```bash
        85:00.0 Processing accelerators: Intel Corporation Device bcce (rev 01)
        85:00.1 Processing accelerators: Intel Corporation Device bcce
        85:00.2 Processing accelerators: Intel Corporation Device bcce
        85:00.3 Processing accelerators: Red Hat, Inc. Virtio network device
        85:00.4 Processing accelerators: Intel Corporation Device bcce
    ```
    
    the command to change to 85 in the evaluation script would be
    
    ```bash
    grep -rli 'b1' * | xargs -i@ sed -i '85' @
    ```

### **OFS Platform (Example:= n6000, n6001, fseries-dk, iseries-dk, custom_board) choice (line 173)**

The script is designed to accommodate many OFS platform choices eg, n6000, n6001, fseries-dk, iseries-dk or a custom_board of your choice. By default the script defaults to n6001 as shown below and is set by a variable on line 173 of the ofs_d5005_eval.sh script.

      export OFS_PLATFORM=n6001

but the user can switch platform by changing the OFS_PLATFORM variable, so for example if the user wants to switch to the i-series development kit the command would be

      export OFS_PLATFORM=iseries-dk

The ofs_d5005_eval.sh script has now been modified to the server set-up and the user can proceed to build, compile and simulate the OFS stack
<br>


**Figure 3-1 ofs_d5005_eval.sh Evaluation Menu**

![adp-eval-menu](images/ofs_d5005_adp_eval_menu.png)

### **3.1.1 TOOLS MENU**



By selecting "List of Documentation for ADP ${{env.D5005_BOARD}} Project," a list of links to the latest OFS documentation appears. Note that these links will take you to documentation for the most recent release which may not correspond to the release version you are evaluating. To find the documentation specific to your release, ensure you clone the OFS tag that corresponds to your OFS version.

By selecting "Check Versions of Operating System and Quartus Premier Design Suite", the tool verifies correct Operating System, Quartus version, kernel parameters, license files and paths to installed software tools.

![adp-tools-menu](images/ofs_d5005_adp_tools_menu.png)


| Menu Option                                                  | Example Output                                               |
| ------------------------------------------------------------ | ------------------------------------------------------------ |
| 1 - List of Documentation for ADP ${{env.D5005_MODEL}} Project | Open FPGA Stack Overview Guides you through the setup and build steps to evaluate the OFS solution [https://ofs.github.io](https://ofs.github.io/) |
| 2 - Check versions of Operating System and Quartus Premier Design Suite (QPDS) | Checking Linux release <br />Linux version ${{env.D5005_KERNEL_VER_BASE}}-dfl <br /><br />Checking RedHat release <br />Red Hat Enterprise Linux release ${{env.D5005_HOST_OS_S}}  <br /><br />Checking Ubuntu release cat: /etc/lsb-release: No such file or directory  <br /><br />Checking Kernel parameters <br />BOOT_IMAGE=(hd0,msdos1)/vmlinuz-${{env.D5005_KERNEL_VER_BASE}}-dfl-20${{env.D5005_QUARTUS_PRO_VER_S}}-1 root=/dev/mapper/rhel-root ro crashkernel=auto resume=/dev/mapper/rhel-swap rd.lvm.lv=rhel/root rd.lvm.lv=rhel/swap rhgb quiet intel_iommu=on pcie=realloc hugepagesz=2M hugepages=200  <br /><br />Checking Licenses LM_LICENSE_FILE is set to port@socket number:port@socket number DW_LICENSE_FILE is set to port@socket number:port@socket number SNPSLMD_LICENSE_FILE is set to port@socket number:port@socket number  <br /><br />Checking Tool versions QUARTUS_HOME is set to /home/intelFPGA_pro/${{env.D5005_QUARTUS_PRO_VER_S}}/quartus QUARTUS_ROOTDIR is set to /home/intelFPGA_pro/${{env.D5005_QUARTUS_PRO_VER_S}}/quartus IMPORT_IP_ROOTDIR is set to /home/intelFPGA_pro/${{env.D5005_QUARTUS_PRO_VER_S}}/quartus/../ip QSYS_ROOTDIR is set to /home/intelFPGA_pro/${{env.D5005_QUARTUS_PRO_VER_S}}/quartus/../qsys/bin  <br />Checking QPDS Patches Quartus Prime Shell Version ${{env.D5005_QUARTUS_PRO_VER_S}} |


### **3.1.2 HARDWARE MENU**



Identifies card by PCIe number, checks power, temperature and current firmware configuration.

![adp-hardware-menu](images/ofs_d5005_adp_hardware_menu.png)

| Menu Option                                                  | Example Output                                               |
| ------------------------------------------------------------ | ------------------------------------------------------------ |
| 3 - Identify Acceleration Development Platform (ADP) ${{env.D5005_MODEL}} Hardware via PCIe | PCIe card detected as 86:00.0 Processing accelerators: Intel Corporation Device bcce (rev 01) Host Server is connected to SINGLE card configuration |
| 4 - Identify the Board Management Controller (BMC) Version and check BMC sensors | Intel FPGA Programmable Acceleration Card ${{env.D5005_MODEL}}<br/>Board Management Controller, MAX10 NIOS FW version: ${{env.D5005_BMC_FW_VER}}<br/>Board Management Controller, MAX10 Build version: ${{env.D5005_BMC_RTL_VER}}<br/>//****** BMC SENSORS ******//<br/>Object Id : 0xF000000<br/>PCIe s:b:d.f : 0000:86:00.0<br/>Vendor Id : 0x8086<br/>Device Id : 0xBCCE<br/>SubVendor Id : 0x8086<br/>SubDevice Id : 0x138D<br/>Socket Id : 0x00<br/>Ports Num : 01<br/>Bitstream Id : ${{env.D5005_BITSTREAM_ID}}<br/>Bitstream Version : 4.0.1<br/>Pr Interface Id : ${{env.D5005_PR_ID}} |
| 5 - Identify the FPGA Management Engine (FME) Version        | Intel FPGA Programmable Acceleration Card ${{env.D5005_MODEL}}<br/>Board Management Controller, MAX10 NIOS FW version: ${{env.D5005_BMC_FW_VER}}<br/>Board Management Controller, MAX10 Build version: ${{env.D5005_BMC_RTL_VER}}<br/>//****** FME ******//<br/>Object Id : 0xF000000<br/>PCIe s:b:d.f : 0000:86:00.0<br/>Vendor Id : 0x8086<br/>Device Id : 0xBCCE<br/>SubVendor Id : 0x8086<br/>SubDevice Id : 0x138D<br/>Socket Id : 0x00<br/>Ports Num : 01<br/>Bitstream Id : ${{env.D5005_BITSTREAM_ID}}<br/>Bitstream Version : 4.0.1<br/>Pr Interface Id : ${{env.D5005_PR_ID}}<br/>Boot Page : user |
| 6 - Check Board Power and Temperature                        | Intel FPGA Programmable Acceleration Card ${{env.D5005_MODEL}}<br/>Board Management Controller, MAX10 NIOS FW version: ${{env.D5005_BMC_FW_VER}}<br/>Board Management Controller, MAX10 Build version: ${{env.D5005_BMC_RTL_VER}}<br/>//****** POWER ******//<br/>Object Id : 0xF000000<br/>PCIe s:b:d.f : 0000:86:00.0<br/>Vendor Id : 0x8086<br/>Device Id : 0xBCCE<br/>SubVendor Id : 0x8086<br/>SubDevice Id : 0x138D<br/>Socket Id : 0x00<br/>Ports Num : 01<br/>Bitstream Id : ${{env.D5005_BITSTREAM_ID}}<br/>Bitstream Version : 4.0.1<br/>Pr Interface Id : ${{env.D5005_PR_ID}}<br/>( 1) VCCERAM Voltage : 0.90 Volts<br/>etc ......................<br/><br/>Intel FPGA Programmable Acceleration Card ${{env.D5005_MODEL}}<br/>Board Management Controller, MAX10 NIOS FW version: ${{env.D5005_BMC_FW_VER}}<br/>Board Management Controller, MAX10 Build version: ${{env.D5005_BMC_RTL_VER}}<br/>//****** TEMP ******//<br/>Object Id : 0xF000000<br/>PCIe s:b:d.f : 0000:86:00.0<br/>Vendor Id : 0x8086<br/>Device Id : 0xBCCE<br/>SubVendor Id : 0x8086<br/>SubDevice Id : 0x138D<br/>Socket Id : 0x00<br/>Ports Num : 01<br/>Bitstream Id : ${{env.D5005_BITSTREAM_ID}}<br/>Bitstream Version : 4.0.1<br/>Pr Interface Id : ${{env.D5005_PR_ID}}<br/>( 1) VCCT Temperature : 57.00 Celsius<br/>etc ...................... |
| 7 - Check Accelerator Port status                            | //****** PORT ******// Object Id : 0xEF00000<br/>PCIe s:b:d.f : 0000:86:00.0<br/>Vendor Id : 0x8086<br/>Device Id : 0xBCCE<br/>SubVendor Id : 0x8086<br/>SubDevice Id : 0x138D<br/>Socket Id : 0x00 |
| 8 - Check MAC and PHY status                                 | Intel FPGA Programmable Acceleration Card ${{env.D5005_MODEL}}<br/>Board Management Controller, MAX10 NIOS FW version: ${{env.D5005_BMC_FW_VER}}<br/>Board Management Controller, MAX10 Build version: ${{env.D5005_BMC_RTL_VER}}<br/>//****** MAC ******//<br/>Object Id : 0xF000000<br/>PCIe s:b:d.f : 0000:86:00.0<br/>Vendor Id : 0x8086<br/>Device Id : 0xBCCE<br/>SubVendor Id : 0x8086<br/>SubDevice Id : 0x138D<br/>Socket Id : 0x00<br/>Ports Num : 01<br/>Bitstream Id : ${{env.D5005_BITSTREAM_ID}}<br/>Bitstream Version : 4.0.1<br/>Pr Interface Id : ${{env.D5005_PR_ID}}<br/>MAC address : 64:4c:36:f:44:1f<br/><br/>Intel FPGA Programmable Acceleration Card ${{env.D5005_MODEL}}<br/>Board Management Controller, MAX10 NIOS FW version: ${{env.D5005_BMC_FW_VER}}<br/>Board Management Controller, MAX10 Build version: ${{env.D5005_BMC_RTL_VER}}<br/>//****** PHY ******//<br/>Object Id : 0xF000000<br/>PCIe s:b:d.f : 0000:86:00.0<br/>Vendor Id : 0x8086<br/>Device Id : 0xBCCE<br/>SubVendor Id : 0x8086<br/>SubDevice Id : 0x138D<br/>Socket Id : 0x00<br/>Ports Num : 01<br/>Bitstream Id : ${{env.D5005_BITSTREAM_ID}}<br/>Bitstream Version : 4.0.1<br/>Pr Interface Id : ${{env.D5005_PR_ID}} |

### **3.1.3 FIM/PR BUILD MENU**



Builds FIM, Partial Reconfiguration Region and Remote Signal Tap

![adp-fim-pr-build](images/ofs_d5005_adp_fim_pr_build_menu.png)


| Menu Option                                                  | Description                                                  |
| ------------------------------------------------------------ | ------------------------------------------------------------ |
| 9 - Check ADP software versions for ADP ${{env.D5005_BOARD}} Project | OFS_ROOTDIR is set to /home/user_area/${{env.D5005_OFS_FIM_RELEASE}}/${{env.D5005_OFS_FIM_REPO}}<br />OPAE_SDK_REPO_BRANCH is set to release/${{env.D5005_OPAE_TAG}} <br />OPAE_SDK_ROOT is set to /home/user_area/${{env.D5005_OFS_FIM_RELEASE}}/${{env.D5005_OFS_FIM_REPO}}/../opae-sdk <br />LD_LIBRARY_PATH is set to /home/user_area/${{env.D5005_OFS_FIM_RELEASE}}/${{env.D5005_OFS_FIM_REPO}}/../opae-sdk/lib64: |
| 10 - Build FIM for ${{env.D5005_BOARD}} Hardware           | This option builds the FIM based on the setting for the $ADP_PLATFORM, $FIM_SHELL environment variable. <br />Check these variables in the following file ofs_d5005_eval.sh |
| 11 - Check FIM Identification of FIM for ${{env.D5005_BOARD}} Hardware | The FIM is identified by the following file fme-ifc-id.txt located at $OFS_ROOTDIR/$FIM_WORKDIR/syn/syn_top/ |
| 12 - Build Partial Reconfiguration Tree for ${{env.D5005_BOARD}} Hardware | This option builds the Partial Reconfiguration Tree which is needed for AFU testing/development and also for the OneAPI build flow |
| 13 - Build Base FIM Identification(ID) into PR Build Tree template | This option copies the contents of the fme-ifc-id.txt into the Partial Reconfiguration Tree to allow the FIM amd Partial Reconfiguration Tree to match and hence allow subsequent insertion of AFU and OneAPI workloads |
| 14 - Build Partial Reconfiguration Tree for ${{env.D5005_BOARD}} Hardware with Remote Signal Tap | This option builds the Partial Reconfiguration Tree which is needed for AFU testing/development and also for the OneAPI build flow and for the Remote Signal Tap flow |
| 15 - Build Base FIM Identification(ID) into PR Build Tree template with Remote Signal Tap | This option copies the contents of the fme-ifc-id.txt into the Partial Reconfiguration Tree for Remote Signal Tap to allow the FIM amd Partial Reconfiguration Tree to match and hence allow subsequent insertion of AFU and OneAPI workloads |



### **3.1.4 HARDWARE PROGRAMMING/DIAGNOSTIC MENU**


The following submenu allows you to:
* Program and check flash 
* Perform a remote system update (RSU) of the FPGA image into the FPGA
* Bind virtual functions to VFIO PCIe driver 
* Run host exerciser (HE) commands such as loopback to test interfaces VFIO PCI driver binding
* Read the control and status registers (CSRs) for bound modules that are part of the OFS reference design.

![adp-hw-programming](images/ofs_d5005_adp_hardware_programming_diagnostic_menu.png)

| Menu Option                                                  | Description                                                  |
| ------------------------------------------------------------ | ------------------------------------------------------------ |
| 16 - Program BMC Image into ${{env.D5005_BOARD}} Hardware  | The user must place a new BMC flash file in the following directory $OFS_ROOTDIR/bmc_flash_files. Once the user executes this option a new BMC image will be programmed. A remote system upgrade command is initiated to store the new BMC image |
| 17 - Check Boot Area Flash Image from ${{env.D5005_BOARD}} Hardware | This option checks which location area in FLASH the image will boot from, the default is user1  Boot Page : user1 |
| 18 - Program FIM Image into user1 area for ${{env.D5005_BOARD}} Hardware | This option programs the FIM image "${{env.D5005_MODEL}}_page1_unsigned.bin" into user1 area in flash |
| 19 - Initiate Remote System Upgrade (RSU) from user1 Flash Image into ${{env.D5005_BOARD}} Hardware | This option initiates a Remote System Upgrade and soft reboots the server and re-scans the PCIe bus for the new image to be loaded  <br /><br />2022-12-13 07:31:33,244 - [[pci_address(0000:86:00.0), pci_id(0x8086, 0xbcce, 0x8086, 0x138d)]] performing RSU operation <br />2022-12-13 07:31:33,249 - [[pci_address(0000:85:00.0), pci_id(0x8086, 0x2030, 0x1590, 0x00ea)]] removing device from PCIe bus <br />2022-12-13 07:31:34,333 - waiting 10.0 seconds for boot <br />2022-12-13 07:31:44,344 - rescanning PCIe bus: /sys/devices/pci0000:85/pci_bus/0000:85 2022-12-13 07:31:44,377 - RSU operation complete |
| 20 - Check PF/VF Mapping Table, vfio-pci driver binding and accelerator port status | This option checks the current vfio-pci driver binding for the PF's and VF's |
| 21 - Unbind vfio-pci driver                                  | This option unbinds the vfio-pci driver for the PF's and VF's |
| 22 - Create Virtual Functions (VF) and bind driver to vfio-pci ${{env.D5005_BOARD}} Hardware | This option creates vfio-pci driver binding for the PF's and VF's Once the VF's have been bound to the driver the user can select menu option 20 to check that the new drivers are bound |
| 23 - Run HE-LB Test                                          | This option runs 5 tests  1) checks and generates traffic with the intention of exercising the path from the AFU to the Host at full bandwidth 2) run a loopback throughput test using one cacheline per request 3) run a loopback read test using four cachelines per request 4) run a loopback write test using four cachelines per request 5) run a loopback throughput test using four cachelines per request |
| 24 - Run HE-MEM Test                                         | This option runs 2 tests  1) Checking and generating traffic with the intention of exercising the path from FPGA connected DDR; data read from the host is written to DDR, and the same data is read from DDR before sending it back to the host 2) run a loopback throughput test using one cacheline per request |
| 25 - Run HE-HSSI Test                                        | This option runs 1 test  HE-HSSI is responsible for handling client-side ethernet traffic. It wraps the 10G and 100G HSSI AFUs, and includes a traffic generator and checker. The user-space tool hssi exports a control interface to the HE-HSSI's AFU's packet generator logic  1) Send traffic through the 10G AFU |
| 26 - Read from CSR (Command and Status Registers) for ${{env.D5005_BOARD}} Hardware | This option reads from the following CSR's HE-LB Command and Status Register Default Definitions HE-MEM Command and Status Register Default Definitions HE-HSSI Command and Status Register Default Definitions |



### **3.1.5  HARDWARE AFU TESTING MENU**


This submenu tests partial reconfiguration by building and loading an memory-mapped I/O example AFU/workload, executes software from host, and tests remote signal tap.

![adp-hw-afu-testing](images/ofs_d5005_adp_harwdare_afu_testing_menu.png)

| Menu Option                                                  | Description                                                  |
| ------------------------------------------------------------ | ------------------------------------------------------------ |
| 27 - Build and Compile host_chan_mmio example                | This option builds the host_chan_mmio example from the following repo $OFS_PLATFORM_AFU_BBB_EXTERNAL/plat_if_tests/$AFU_TEST_NAME, where AFU_TEST_NAME=host_chan_mmio. This produces a GBS (Green Bit Stream) binary file ready for hardware programming |
| 28 - Execute host_chan_mmio example                          | This option builds the host code for host_chan_mmio example and programs the GBS file and then executes the test |
| 29 - Modify host_chan_mmio example to insert Remote Signal Tap | This option inserts a pre-defined host_chan_mmio.stp Signal Tap file into the OFS code to allow a user to debug the host_chan_mmio AFU example |
| 30 - Build and Compile host_chan_mmio example with Remote Signal Tap | This option builds the host_chan_mmio example from the following repo $OFS_PLATFORM_AFU_BBB_EXTERNAL/plat_if_tests/$AFU_TEST_NAME, where AFU_TEST_NAME=host_chan_mmio. This produces a GBS (Green Bit Stream) binary file ready for hardware programming with Remote Signal tap enabled |
| 31 - Execute host_chan_mmio example with Remote Signal Tap   | This option builds the host code for host_chan_mmio example and programs the GBS file and then executes the test. The user must open the Signal Tap window when running the host code to see the transactions in the Signal Tap window |



### **3.1.6 HARDWARE AFU BBB TESTING MENU**


This submenu tests partial reconfiguration using a hello_world example AFU/workload, executes sw from the host


![afu-bbb-testing](images/ofs_d5005_adp_harwdare_afu_bbb_testing_menu.png)




| Menu Option                                | Description                                                  |
| ------------------------------------------ | ------------------------------------------------------------ |
| 32 - Build and Compile hello_world example | This option builds the hello_ world example from the following repo $FPGA_BBB_CCI_SRC/tutorial/afu_types/01_pim_ifc/$AFU_BBB_TEST_NAME, where AFU_BBB_NAME=hello_world. This produces a GBS (Green Bit Stream) file ready for hardware programming |
| 33 - Execute hello_world example           | This option builds the host code for hello_world example and programs the GBS file and then executes the test |




### **3.1.7 ADP ONEAPI PROJECT MENU**



Builds OneAPI kernel, executes the software from host and runs diagnostic tests

![](images/ofs_d5005_adp_oneapi_project_menu.png)

| Menu Option                                                  | Result                                                       |
| ------------------------------------------------------------ | ------------------------------------------------------------ |
| 34 - Check oneAPI software versions for ${{env.D5005_BOARD}} Project | This option checks the setup of the oneAPI software and adds the relevant oneAPI environment variables to the terminal. This option also informs the user to match the oneAPI software version to the oneAPI-samples version |
|                                                              |                                                              |
| 35 - Build and clone shim libraries required by oneAPI host  | This option builds the oneAPI directory structure            |
| 36 - Install OneAPI Host Driver                              | This option Installs the oneAPI Host driver at the following location /opt/Intel/OpenCLFPGA/oneAPI/Boards/, and requires sudo permission |
| 37 - Uninstall One API Host Driver                           | This option Uninstall's the oneAPI Host driver, and requires sudo permissions |
| 38 - Diagnose oneAPI Hardware                                | This option Checks ICD (Intel Client Driver) and FCD (FPGA Client Driver), oneAPI library locations and detects whether oneAPI BSP is loaded into the FPGA |
| 39 - Build oneAPI BSP ${{env.D5005_OFS_FIM_REPO}} Default Kernel (hello_world) | This option Builds the oneAPI BSP using hello_world kernel   |
| 40 - Build oneAPI MakeFile Environment                       | This option Builds the oneAPI environment using a Makefile for kernel insertion |
| 41 - Compile oneAPI Sample Application (board_test) for Emulation | This option compiles the board_test kernel for Emulation     |
| 42 - Run oneAPI Sample Application (board_test) for Emulation | This option executes the board_test kernel for Emulation     |
| 43 - Generate oneAPI Optimization report for (board_test)    | This option generates an optimization report for the board_test kernel |
| 44 - Check PF/VF Mapping Table, vfio-pci driver binding and accelerator port status | This option checks the current vfio-pci driver binding for the PF's and VF's |
| 45 - Unbind vfio-pci driver                                  | This option unbinds the vfio-pci driver for the PF's and VF's |
| 46 - Create Virtual Function (VF) and bind driver to vfio-pci ${{env.D5005_BOARD}} Hardware | This option creates vfio-pci driver binding for the PF's and VF's Once the VF's have been bound to the driver the user can select menu option 45 to check that the new drivers are bound |
| 47 - Program oneAPI BSP ${{env.D5005_OFS_FIM_REPO}} Default Kernel (hello_world) | This option programs the FPGA with a aocx file based on the hello_world kernel |
| 48 - Compile oneAPI Sample Application (board_test) for Hardware | This option compiles the board_test kernel for Hardware      |
| 49 - Run oneAPI Sample Application (board_test) for Hardware | This option builds the host code for board_test kernel and executes the program running through kernel and host bandwidth tests |



### **3.1.8 UNIT TEST PROJECT MENU**



Builds, compiles and runs standalone simulation block tests. More unit test examples are found at the following location ${{env.D5005_OFS_FIM_REPO}}/sim/unit_test 

![](images/ofs_d5005_adp_unit_test_project_menu.png)

| Menu Option                                         | Result                                                       |
| --------------------------------------------------- | ------------------------------------------------------------ |
| 50 - Generate Simulation files for Unit Test        | This option builds the simulation file set for running a unit test simulation |
| 51 - Simulate Unit Test dfh_walker and log waveform | This option runs the dfh_walker based on the environment variable "UNIT_TEST_NAME=dfh_walker" in the evaluation script. A user can change the test being run by modifying this variable |




### **3.1.9 ADP UVM PROJECT MENU**


Builds, compiles and runs full chip simulation tests. The user should execute the options sequentially ie 52, 53, 54 and 55


![](images/ofs_d5005_adp_uvm_project_menu.png)



| Menu Option                                                  | Description                                                  |
| ------------------------------------------------------------ | ------------------------------------------------------------ |
| 52 - Check UVM software versions for ${{env.D5005_BOARD}} Project | DESIGNWARE_HOME is set to /home/synopsys/vip_common/${{env.D5005_DESIGNWARE_VER}} UVM_HOME is set to /home/synopsys/vcsmx/${{env.D5005_SIM_VCS_VER_S}}/linux64/rhel/etc/uvm VCS_HOME is set to /home/synopsys/vcsmx/${{env.D5005_SIM_VCS_VER_S}}/linux64/rhel VERDIR is set to /home/user_area/${{env.D5005_OFS_FIM_RELEASE}}/${{env.D5005_OFS_FIM_REPO}}/verification VIPDIR is set to /home/user_area/${{env.D5005_OFS_FIM_RELEASE}}/${{env.D5005_OFS_FIM_REPO}}/verification |
| 53 - Compile UVM IP                                          | This option compiles the UVM IP                              |
| 54 - Compile UVM RTL and Testbench                           | This option compiles the UVM RTL and Testbench               |
| 55 - Simulate UVM ofs_mmio_test and log waveform             | This option runs the dfh_walking test based on the environment variable "UVM_TEST_NAME=dfh_walking_test" in the evaluation script. A user can change the test being run by modifying this variable |
| 56 - Simulate all UVM test cases (Regression Mode)           | This option runs the ${{env.D5005_BOARD}} regression mode, cycling through all UVM tests defined in /${{env.D5005_OFS_FIM_REPO}}/verification/tests/test_pkg.svh file |




### **3.1.10 ADP BUILD ALL PROJECT MENU**


Builds the complete OFS flow, good for regression testing and overnight builds

For this menu, a user can run a sequence of tests (compilation, build and simulation) and executes them sequentially. After the script is successfully executed, a set of binary files is produced which a you can use to evaluate your hardware. Log files are also produced which checks whether the tests passed.

 A user can run a sequence of tests and execute them sequentially. In the example below when the user selects option 57 from the main menu the script will execute 23 tests ie (main menu options 2, 9, 10, 11, 12, 13, 14, 15, 27, 29, 30, 32, 34, 35, 39, 40, 48, 50, 51, 52, 53, 54 and 55. These 23 menu options are chosen to build the complete OFS flow covering build, compile and simulation.


![](images/ofs_d5005_adp_build_all_project_menu.png)


| Menu Option                                                  | Result                                                       |
| ------------------------------------------------------------ | ------------------------------------------------------------ |
| 57 - Build and Simulate Complete ${{env.D5005_BOARD}}  Project | Generating Log File with date and timestamp Log file written to /home/user_area/${{env.D5005_OFS_FIM_RELEASE}}/log_files/${{env.D5005_MODEL}}_log_2022_11_10-093649/${{env.D5005_OFS_FIM_REPO}}_eval.log |

**Definition of Multi-Test Set-up**


Menu Option 57 above in the evaluation script can be refined to tailor the number of tests the users runs. The set-up is principally defined by the variable below

MULTI_TEST[A,B]=C

where

A= Total Number of menu options in script<br>
B= Can be changed to a number to select the test order<br>
C= Menu Option in Script<br>

Example 1<br>
MULTI_TEST[57,0]=2

A= 57 is the total number of options in the script<br>
B= 0 indicates that this is the first test to be run in the script<br>
C= Menu option in Script ie 2- List of Documentation for ADP ${{env.D5005_BOARD}} Project<br>

Example 2<br>
MULTI_TEST[57,0]=2<br>
MULTI_TEST[57,1]=9<br>

In the example above two tests are run in order ie 0, and 1 and the following menu options are executed ie 2- List of Documentation for ADP ${{env.D5005_BOARD}} Project and 9 - Check ADP software versions for ADP ${{env.D5005_BOARD}} Project

The user can also modify the build time by de-selecting options they do not wish to use, see below for a couple of use-case scenarios.

**Default User Case**

A user can run a sequence of tests and execute them sequentially. In the example below when the user selects option 57 from the main menu the script will execute 23 tests ie (main menu options 2, 9, 10, 11, 12, 13, 14, 15, 27, 29, 30, 32, 34, 35, 39, 40, 48, 50, 51, 52, 53, 54 and 55. All other tests with an "X" indicates do not run that test

![adp-build-default](images/ofs_d5005_default_build.png)

**User Case for ADP FIM/PR BUILD MENU**

In the example below when the user selects option 57 from the main menu the script will only run options from the ADP FIM/PR BUILD MENU (7 options, main menu options 9, 10, 11, 12, 13, 14 and 15). All other tests with an "X" indicates do not run that test.

![user_case1_build](images/ofs_d5005_user_case1_build.png)

<br>

## **4 Common Test Scenarios**

This section will describe the most common compile build scenarios if a user wanted to evaluate an acceleration card on their server. The Pre-requisite column indicates the menu commands that must be run before executing the test eg To run Test 5 then a user needs to have run option 10, 12 and 13 before running options 20, 21, 22, 27 and 28.

| Test   | Test Scenario                                                | Pre-Requisite Menu Option | Menu Option                                |
| ------ | ------------------------------------------------------------ | ------------------------- | ------------------------------------------ |
| Test 1 | FIM Build                                                    | -                         | 10                                         |
|        |                                                              |                           |                                            |
| Test 2 | Partial Reconfiguration Build                                | 10                        | 12                                         |
|        |                                                              |                           |                                            |
| Test 3 | Program FIM and perform Remote System Upgrade                | 10                        | 18, 19                                     |
|        |                                                              |                           |                                            |
| Test 4 | Bind PF and VF to vfio-pci drivers                           | -                         | 20, 21, 22                                 |
|        |                                                              |                           |                                            |
| Test 5 | Build, compile and test AFU on hardware                      | 10, 12, 13                | 20, 21, 22, 27, 28                         |
|        |                                                              |                           |                                            |
| Test 6 | Build, compile and test AFU Basic Building Blocks on hardware | 10, 12, 13                | 20, 21, 22, 32, 33                         |
|        |                                                              |                           |                                            |
| Test 7 | Build, compile and test oneAPI on hardware                   | 10, 12, 13                | 34, 35, 36, 39, 40, 44, 45, 46, 47, 48, 49 |
|        |                                                              |                           |                                            |
| Test 8 | Build and Simulate Unit Tests                                | -                         | 50, 51                                     |
|        |                                                              |                           |                                            |
| Test 9 | Build and Simulate UVM Tests                                 | -                         | 52, 53, 54, 55                             |

## Notices & Disclaimers

Altera® Corporation technologies may require enabled hardware, software or service activation. No product or component can be absolutely secure. Performance varies by use, configuration and other factors. Your costs and results may vary. You may not use or facilitate the use of this document in connection with any infringement or other legal analysis concerning Altera or Intel products described herein. You agree to grant Altera Corporation a non-exclusive, royalty-free license to any patent claim thereafter drafted which includes subject matter disclosed herein. No license (express or implied, by estoppel or otherwise) to any intellectual property rights is granted by this document, with the sole exception that you may publish an unmodified copy. You may create software implementations based on this document and in compliance with the foregoing that are intended to execute on the Altera or Intel product(s) referenced in this document. No rights are granted to create modifications or derivatives of this document. The products described may contain design defects or errors known as errata which may cause the product to deviate from published specifications. Current characterized errata are available on request. Altera disclaims all express and implied warranties, including without limitation, the implied warranties of merchantability, fitness for a particular purpose, and non-infringement, as well as any warranty arising from course of performance, course of dealing, or usage in trade. You are responsible for safety of the overall system, including compliance with applicable safety-related requirements or standards. © Altera Corporation. Altera, the Altera logo, and other Altera marks are trademarks of Altera Corporation. Other names and brands may be claimed as the property of others.

OpenCL* and the OpenCL* logo are trademarks of Apple Inc. used by permission of the Khronos Group™.  
[License quartus-0.0-0.01iofs-linux.run]: https://github.com/OFS/ofs-d5005/blob/release/1.0.x/license/quartus-0.0-0.01iofs-linux.run
[OFS D5005 FIM Github Branch]: https://github.com/OFS/ofs-d5005
[OFS FIM_COMMON Github Branch]: https://github.com/OFS/ofs-fim-common
[OPAE SDK Branch]: https://github.com/OFS/opae-sdk/tree/${{env.D5005_OPAE_TAG}}
[OPAE SDK Tag]: https://github.com/OFS/opae-sdk/releases/tag/${{env.D5005_OPAE_TAG}}
[OPAE SDK SIM Branch]: https://github.com/OFS/opae-sim/tree/${{env.D5005_OPAE_TAG}}
[OPAE SDK SIM Tag]: https://github.com/OFS/opae-sim/releases/tag/${{env.D5005_OPAE_TAG}}
[Linux DFL]: https://github.com/OFS/linux-dfl
[Kernel Driver Branch]: https://github.com/OFS/linux-dfl/tree/${{env.D5005_KERNEL_TAG}}
[Kernel Driver Tag]: https://github.com/OFS/linux-dfl/releases/tag/${{env.D5005_KERNEL_TAG}}
[OFS Release]: https://github.com/OFS/ofs-d5005/releases/
[Quartus® Prime Pro Edition Linux]: https://www.altera.com/downloads

[Qualified Servers]: https://www.mouser.com/en/ProductDetail/Altera/BD-ACD-D5005-1?qs=BJlw7L4Cy78sMIB68zPdIA%3D%3D
[Open FPGA Stack Reference Manual - MMIO Regions section]: https://ofs.github.io/${{env.D5005_OFS_FIM_RELEASE}}/hw/d5005/reference_manuals/ofs_fim/mnl_fim_ofs_d5005/#7-mmio-regions
[Device Feature Header (DFH) structure]: https://ofs.github.io/${{env.D5005_OFS_FIM_RELEASE}}/hw/d5005/reference_manuals/ofs_fim/mnl_fim_ofs_d5005/#721-device-feature-header-dfh-structure
[FPGA Device Feature List (DFL) Framework Overview]: https://github.com/ofs/linux-dfl/blob/fpga-ofs-dev/Documentation/fpga/dfl.rst#fpga-device-feature-list-dfl-framework-overview
[ofs-platform-afu-bbb]: https://github.com/OFS/ofs-platform-afu-bbb
[PIM Core Concepts]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_core_concepts.md
[Connecting an AFU to a Platform using PIM]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_AFU_interface.md
[AFU Tutorial]: https://github.com/OFS/examples-afu/tree/main/tutorial
[AFU types]: https://github.com/OFS/examples-afu/tree/main/tutorial/afu_types
[Host Channel]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_ifc_host_channel.md
[Local Memory]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_ifc_local_mem.md
[OPAE C API]: https://ofs.github.io/${{env.D5005_OFS_FIM_RELEASE}}/sw/fpga_api/prog_guide/readme/#opae-c-api-programming-guide
[example AFUs]: https://github.com/OFS/examples-afu.git
[PIM Tutorial]: https://github.com/OFS/examples-afu/tree/main/tutorial
[Non-PIM AFU Development]: https://github.com/OFS/examples-afu/tree/main/tutorial
[Unit Level Simulation]: https://ofs.github.io/${{env.D5005_OFS_FIM_RELEASE}}/hw/d5005/dev_guides/fim_dev/ug_dev_fim_ofs_d5005/#412-unit-level-simulation
[OFS AFU Development Guide]: https://ofs.github.io/${{env.D5005_OFS_FIM_RELEASE}}/hw/d5005/dev_guides/afu_dev/ug_dev_afu_d5005/

[Security User Guide: Open FPGA Stack for Altera Stratix 10® PCIe Attach FPGAs]: https://github.com/otcshare/ofs-bmc/blob/main/docs/user_guides/security/ug-pac-security.md
[Board Management User Guide]: https://github.com/otcshare/ofs-bmc/tree/main/docs/user_guides/bmc/ug_dev_bmc_ofs_n600x.md
[OPAE.io]: https://ofs.github.io/${{env.D5005_OFS_FIM_RELEASE}}/sw/fpga_api/quick_start/readme/
[OPAE GitHub]: https://github.com/OFS/opae-sdk

[5.0 OPAE Software Development Kit]: https://ofs.github.io/${{env.D5005_OFS_FIM_RELEASE}}/hw/d5005/user_guides/ug_qs_ofs_d5005/ug_qs_ofs_d5005/#50-opae-software-development-kit
[README_ofs_d5005_eval.txt]: https://github.com/OFS/ofs-d5005/blob/release/1.0.x/eval_scripts/README_ofs_d5005_eval.txt
[FIM MMIO Regions]: https://ofs.github.io/${{env.D5005_OFS_FIM_RELEASE}}/hw/d5005/reference_manuals/ofs_fim/mnl_fim_ofs_d5005/#mmio_regions

[evaluation script]: https://github.com/OFS/ofs-d5005/releases/tag/${{env.D5005_OFS_FIM_TAG}}
[OFS]: https://github.com/OFS
[OFS GitHub page]: https://ofs.github.io
[DFL Wiki]: https://github.com/OPAE/linux-dfl/wiki
[release notes]: ${{env.D5005_OFS_FIM_RELEASE_PAGE_URL}}

[Memory Subsystem Altera IP User Guide]: https://docs.altera.com/r/docs/789389/24.1/agilextm-7-f-series-and-i-series-fpga-memory-subsystem-ip-user-guide/device-feature-list
[Ethernet Subsystem Altera IP User Guide]: https://docs.altera.com/r/docs/773413/25.3/ethernet-subsystem-ip-user-guide/introduction 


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

