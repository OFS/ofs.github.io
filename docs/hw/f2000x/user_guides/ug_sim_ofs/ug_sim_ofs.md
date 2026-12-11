# UVM Simulation User Guide: Open FPGA Stack for Agilex® 7 SoC Attach FPGAs

| Term       | Description                                                  |
| ---------- | ------------------------------------------------------------ |
| AER        | Advanced Error Reporting, The PCIe AER driver is the extended PCI Express error reporting capability providing more robust error reporting. |
| AFU        | Accelerator Functional Unit, Hardware Accelerator implemented in FPGA logic which offloads a computational operation for an application from the CPU to improve performance. Note: An AFU region is the part of the design where an AFU may reside. This AFU may or may not be a partial reconfiguration region |
| BBB        | Basic Building Block, Features within an AFU or part of an FPGA interface that can be reused across designs. These building blocks do not have stringent interface requirements like the FIM's AFU and host interface requires. All BBBs must have a (globally unique identifier) GUID. |
| BKC        | Best Known Configuration, The exact hardware configuration Intel has optimized and validated the solution against. |
| BMC        | Board Management Controller, Acts as the Root of Trust (RoT) on the Intel FPGA PAC platform. Supports features such as power sequence management and board monitoring through on-board sensors. |
| CSR        | Command/status registers (CSR) and software interface, OFS uses a defined set of CSR's to expose the functionality of the FPGA to the host software. |
| DFL        | Device Feature List, A concept inherited from OFS. The DFL drivers provide support for FPGA devices that are designed to support the Device Feature List. The DFL, which is implemented in RTL, consists of a self-describing data structure in PCI BAR space that allows the DFL driver to automatically load the drivers required for a given FPGA configuration. |
| FIM        | FPGA Interface Manager, Provides platform management, functionality, clocks, resets and standard interfaces to host and AFUs. The FIM resides in the static region of the FPGA and contains the FPGA Management Engine (FME) and I/O ring. |
| FME        | FPGA Management Engine, Provides a way to manage the platform and enable acceleration functions on the platform. |
| HEM        | Host Exerciser Module, Host exercisers are used to exercise and characterize the various host-FPGA interactions, including Memory Mapped Input/Output (MMIO), data transfer from host to FPGA, PR, host to FPGA memory, etc. |
| Intel VT-d | Intel Virtualization Technology for Directed I/O, Extension of the VT-x and VT-I processor virtualization technologies which adds new support for I/O device virtualization. |
| IOCTL      | Input/Output Control, System calls used to manipulate underlying device parameters of special files. |
| JTAG       | Joint Test Action Group, Refers to the IEEE 1149.1 JTAG standard; Another FPGA configuration methodology. |
| MMIO       | Memory Mapped Input/Output, Users may map and access both control registers and system memory buffers with accelerators. |
| OFS        | Open FPGA Stack, A modular collection of hardware platform components, open source software, and broad ecosystem support that provides a standard and scalable model for AFU and software developers to optimize and reuse their designs. |
| OPAE SDK   | Open Programmable Acceleration Engine Software Development Kit, A collection of libraries and tools to facilitate the development of software applications and accelerators using OPAE. |
| PAC        | Programmable Acceleration Card: FPGA based Accelerator card  |
| PIM        | Platform Interface Manager, An interface manager that comprises two components: a configurable platform specific interface for board developers and a collection of shims that AFU developers can use to handle clock crossing, response sorting, buffering and different protocols. |
| PR         | Partial Reconfiguration, The ability to dynamically reconfigure a portion of an FPGA while the remaining FPGA design continues to function. In the context of Intel FPGA PAC, a PR bitstream refers to an Intel FPGA PAC AFU. Refer to [Partial Reconfiguration](https://www.altera.com/products/software-tools/quartus-prime/partial-reconfiguration) support page. |
| RSU        | Remote System Update, A Remote System Update operation sends an instruction to the Intel FPGA PAC D5005 device that triggers a power cycle of the card only, forcing reconfiguration. |
| SR-IOV     | Single-Root Input-Output Virtualization, Allows the isolation of PCI Express resources for manageability and performance. |
| TB         | Testbench, Testbench or Verification Environment is used to check the functional correctness of the Design Under Test (DUT) by generating and driving a predefined input sequence to a design, capturing the design output and comparing with-respect-to expected output. |
| UVM        | Universal Verification Methodology, A modular, reusable, and scalable testbench structure via an API framework. |
| VFIO       | Virtual Function Input/Output, An IOMMU/device agnostic framework for exposing direct device access to user space. | 



## **1 Overview**



### **1.1 About this Document**


This document serves as a set-up and user guide for the UVM simulation
tool using OFS. After reviewing the document, you will be able to:

-   Set-up the UVM verification tool suite

-   Run pre-existing UVM unit tests and also create new UVM tests for your design

<br>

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


## **2 Introduction to UVM**


The Functional Verification Environment for OFS is UVM (Universal Verification Methodology) compliant and provides configurable setup for verifying various FIM features in simulation.

The purpose of this document is to demonstrate a full chip level and unit level UVM based verification environment for the current base shell FIM architecture as well as providing examples to extend the setup for different OFS variants by reusing the existing architecture and infrastructure for UVM based verification.

<br>

## **3 Universal Testbench Architecture**


### **3.1 Overview**


The main idea behind UVM is to develop modular, reusable, and a scalable testbench structure by providing an API framework that can be deployed across multiple projects.

### **3.2 Core Verification Concepts**


The following is the list of verification components that will be used to design a UVM testbench architecture:

•	Sequencer<br>
•	Driver<br>
•	Monitor<br>
•	Scoreboard<br>
•	Virtual Sequencer<br>
•	Interface<br>
•	Verification Environment<br>
•	TOP Testbench<br>

Figure 1 provides the general UVM Testbench and the verification components involved in the top-level architecture.

![](images/ofs-uvm_fundmental_concept.png)

**Figure 1 Typical UVM Testbench**

<br>

## **4 OFS Testbench Architecture**


### **4.1 Overview**


OFS (Open FPGA Stack) provides a UVM (Universal Verification Methodology) environment for the FIM with a modular, reusable, and scalable testbench structure via an API framework.

The framework consists of a FIM Testbench which is UVM compliant and integrates third party VIPs from Synopsys for PCI Express, ${{env.COMMON_ARM_AXI}}-Streaming interface and ${{env.COMMON_ARM_AXI}}${{env.COMMON_ARM_AXI}}-Memory Mapped interface for comprehensive verification. The user will need to acquire licenses for these VIPs to use this Testbench. UVM RAL(Register Abstraction Level) is used for CSR (Command and Status Registers) verification. 

The qualified verification IPs will help to detect incorrect protocol behavior, help to focus on FIM features and accelerate the verification process.

Verification components include:

    • FIM monitor to detect correct design behavior
    • FIM assertions for signal level integrity testing
    • Arm AMBA ${{env.COMMON_ARM_AXI}} scoreboards to check data integrity
    • FIM coverage to collect functional data

### **4.2 Base FIM DUT**


The hardware architecture of an Agilex® 7 FIM is based on the OFS hardware architecture. The following is the list of features and subsystems supported in the base shell.

    •	PCIe Subsystem
    •	HSSI Subsystem
    •	Memory Subsystem
    •	HPS Subsystem
    •	FME
    •	AFU with PR support
    •	QSFP Controllers
    •	PMCI Controller, MCTP

![](images/ofs-uvm_DUT_Base_Shell_architecture.png)

**Figure 2 DUT Base Shell Diagram**

Figure 2 shows the high level architecture of an Agilex® 7 Base Shell. It has a Gen4x16, 100G Ethernet Datapath in a 2x4x25G configuration. The Agilex® 7 Base Shell is a shell that will enable a user to build other shell variants for a custom configuration. For the f2000x board there is one shell variant

base_x16<br>

### **4.3 Full Chip Level Verification Archiecture for FIM**


Figure 3 shows a graphical representation a full chip testbench that includes major RTL blocks depicted in a OFS Agilex® 7 based UVM environment 

![](images/ofs-uvm_testbench_architecture.png)

**Figure 3 OFS FIM Testbench**

The major connection is the interface between the Xeon CPU and the FPGA where the PCIe Verification IP is connected to PCIe Subsystem. Therefore, as a full chip simulation environment, PCIe host VIP is the sole VIP/BFM used. PCIe host VIP connects to PCIe device which resides in FPGA in serial mode.

### **4.3.1 Testbench components**


### **4.3.1.1 TB TOP**

TOP is the top level testbench and consists of a FIM DUT instance and top-level UVM Verification Environment instance. It binds RTL inputs with the verification environmnet interfaces to drive stimulus. It also has clock generation and reset driving logic.

### **4.3.1.2 FIM Verification Environment**

This is the top most verification environment class and consists of the protocol specific PCI Express and AXI UVM environment VIP instances, Monitors, Scoreboards, Assertions, Functional coverage Modules and other verification components. It instantiates Virtual sequencers to control stimuli for FIM traffic from different sequencers of the VIPs.

### **4.3.1.3 Synopsys VIPs**


#### **4.3.1.3.1 PCI VIP as Host**

This is Synopsys Licensed PCI Express Gen4 VIP and acts as Root Port. The PCI Express link is connected to the DUT using TX-RX lanes. Agent is an active component and includes a sequencer to generate TLPs, Driver to drive it on a PCI Express link and Monitor to check the protocol correctness.

#### **4.3.1.3.2 AXI-Streaming VIP Monitors**

This is Synopsys Licensed AXI streaming interface Verification IP used as a Passive Agent to monitor AXI-ST links at various points. Please refer to Figure 3 to see all the AXI-ST monitors connected to different modules.

#### **4.3.1.3.3 AXI4-Memory Mapped VIP Monitors**

This is Synopsys Licensed ${{env.COMMON_ARM_AXI}} memory mapped interface Verification IP used in passive mode to observe memory requests. For each master-slave pair, the verification environment has a VIP instantiated in passive mode for monitoring protocol violations and performing data integrity checks.

#### **4.3.1.3.4 AXI4-Lite VIP Monitors**

This is Synopsys Licensed ${{env.COMMON_ARM_AXI}}${{env.COMMON_ARM_AXI}} Lite interface Verification IP used in passive mode to observe MMIO requests. For each master-slave pair, the verification environment has a VIP instantiated in passive mode for monitoring protocol violations and perfoming data integrity checks. Please refer to Figure 3 to see all the ${{env.COMMON_ARM_AXI}}-Lite monitors connected to different modules.

#### **4.3.1.3.5 AXI4-Lite VIP as PMCI Master**

This is Synopsys Licensed ${{env.COMMON_ARM_AXI}} Lite interface Verification IP used to drive and observe MMIO requests as PMCI master. For each master-slave pair, the verification environment has a VIP instantiated in active mode and includes a sequencer to generate MMIO requests, driver to drive these requests on AXI-4 Lite interface to BPF and a monitor for observing protocol violations and data integrity checks. 

### **4.3.1.4 AXI4-S Scoreboard**

The ${{env.COMMON_ARM_AXI}}-S scoreboard checks data integrity of source and sink components. It has input transactions from VIP monitors and a TLP to AXI converter for PCIe TLP packets. It makes sure the valid TLPs or AXI transactions are not missed while traversing from Host to AFU and reverse. The scoreboard will be disabled for error testing especially for invalid TLP requests and UR responses.

### **4.3.1.5 Virtual Sequencer**

The virtual sequencer is the top-level sequencer which controls Enumeration, MMIO Requests, downstream and Upstream traffic as well as HSSI and Memory transactions. It makes sure that the transactions are ordered correctly as per the design specification while running a UVM test simulation.

### **4.3.1.6 FIM Monitor**

The FIM monitor is used for checking the correctness of a specific FIM feature. As an example, a user can add interrupt related checks, error generation and clearing checks, Protocol checker impacts etc. in this component. 

This would be an independent plug-n-play component and can be reused with any user developed UVM FIM TB.

### **4.3.1.7 FIM Assertions**

The assertion component is used for checking the signal level integrity of a specific FIM feature or behavior. As an example, we can add interrupt signal triggering and clear assertions, Error detection to error register bit assertions, protocol checker and clearing logic, FLR behavior assertion etc. in this top-level module. There are alos assertions to make sure the inputs are driven correctly to catch errors in a users simulation. 

This would be an independent plug-n-play component and can be reused with any user developed UVM FIM TB.

### **4.3.1.8 FIM Functional Coverage**

The FIM functional coverage component will have the functional coverage of each feature like interrupts, CSR's, MMIO requests, Byte align transactions, error reporting etc. to demonstrate a variety of FIM features. This will help us to find holes in the design as well as wide verification coverage to make sure thorough testing of a design. It will also provide a user what the FIM is capable of and how much code coverage they are testing.

This would be an independent plug-n-play component and can be reused with any user developed UVM FIM TB.

<br>

## **5 UVM Verification set-up**


To run the tutorial steps in this guide requires the following development environment:

| Item                      | Version|
| ------------------------- | ----------|
| Intel Quartus Prime Pro   | Intel Quartus Prime Pro ${{env.F2000X_QUARTUS_PRO_VER_S}}|
| Simulator                 | ${{env.F2000X_SIM_VCS_VER_L}} or newer for UVM simulation of top level FIM |
| Simulator (Questasim)     | Questasim ${{env.F2000X_SIM_UVM_QS}} or newer for UVM simulation of top level FIM |


## **5.1 UVM Prerequisite**


Retrieve OFS repositories.

The OFS FIM source code is included in the OTCShare GitHub repository. Create a new directory to use as a clean starting point to store the retrieved files.  The following is a short description of each repository, followed by the git commands for cloning.  The instructions section uses the HTTPS git method for cloning repositories.  Cloning the repo using the HTTPS method requires a personal access token.  Please see this blog post for information about obtaining a personal access token [Token authentication requirements for Git operations](https://github.blog/2020-12-15-token-authentication-requirements-for-git-operations/).

Navigate to location for storage of OFS source, create the top-level source directory and clone OFS repositories.

    $ mkdir ${{env.F2000X_OFS_FIM_RELEASE}}
    $ cd ${{env.F2000X_OFS_FIM_RELEASE}}
    $ export OFS_BUILD_ROOT=$PWD
    $ git clone --branch --recurse-submodules https://github.com/ofs-f2000x-pl.git
    
    Cloning into 'ofs-f2000x-pl'...'
    Username for 'https://github.com': <<Enter your git hub username>>
    Password for 'https://<<Your username>>': <<Enter your personal access token>>
    remote: Enumerating objects:  ....
    ...
    ...
    Resolving deltas  ..., done.
    
    $ cd ofs-f2000x-pl
    $ git checkout tags/${{env.F2000X_OFS_FIM_TAG}}

Verify that the correct tag/branch have been checked out        

    $ git describe --tags
    
    $ ${{env.F2000X_OFS_FIM_TAG}}

## **5.2 License Requirements**


The FIM Testbench is UVM compliant and integrates third party VIP's from Synopsys for PCI Express, ${{env.COMMON_ARM_AXI}}-Streaming interface and ${{env.COMMON_ARM_AXI}}${{env.COMMON_ARM_AXI}}-Memory Mapped interface for comprehensive verification. The user will need to acquire licenses for these VIPs to use this TB. UVM RAL (Register Abstraction Layer) is used for CSR Verification.

The Qualified Verification IPs will help to detect incorrect protocol behavior easily, help to focus on FIM features and accelerate the verification process.

    • VCS & DVE
    • SNPS-Assertions
    • Verdi
    • VerdiCoverage
    • VerdiSimDB
    • VerdiTransactionDebugUltra
    • VIP-AMBA-AXI-SVT
    • VIP-AMBA-STREAM-SVT
    • VIP-PCIE-SVT
    • VIP-PCIE-TS-SVT
    • VIP-PCIE-G3-OPT-SVT
    • VIP-Ethernet-SVT

## **5.3 Software Tools Requirements**


The following tools are required for successful UVM set-up

* Python ${{env.F2000X_PYTHON_VER}}
* ${{env.F2000X_SIM_UVM_PCIE}}
* ${{env.F2000X_SIM_UVM_LIC_VCS}}<br>
      Note: Makefile can be modified to use DVE instead of Verdi

* ${{env.F2000X_SIM_UVM_LIC_VCS}} 

## **5.4 Creating a Software Tools Script**


The UVM tool set-up is best done by creating a simple set-up script so all applicable tools are sourced before running the tests.

The following environment variables can be pasted into a script and used prior to running the UVM verification environment

## License Files
    export LM_LICENSE_FILE=
    export SNPSLMD_LICENSE_FILE=

The license environment variables LM_LICENSE_FILE and SNPSLMD_LICENSE_FILE can point to a server license on your system.

## General Environment Variables
    export IOFS_BUILD_ROOT=$PWD
    export OFS_ROOTDIR=<user_path>/ofs-f2000x-pl
    export WORKDIR=$OFS_ROOTDIR

## Quartus Tools
    export QUARTUS_HOME=<user_path>/intelFPGA_pro/${{env.F2000X_QUARTUS_PRO_VER_S}}/quartus
    export QUARTUS_ROOTDIR=$QUARTUS_HOME
    export QUARTUS_INSTALL_DIR=$QUARTUS_ROOTDIR
    export QUARTUS_ROOTDIR_OVERRIDE=$QUARTUS_ROOTDIR
    export IMPORT_IP_ROOTDIR=$QUARTUS_ROOTDIR/../ip
    export QSYS_ROOTDIR=$QUARTUS_ROOTDIR/../qsys/bin
    export PATH=$QUARTUS_HOME/bin:$QUARTUS_HOME/qsys/bin:$QUARTUS_HOME/sopc_builder/bin/:$PATH

## Synopsys Verification Tools
    export DESIGNWARE_HOME=<user_path>/synopsys/vip_common/${{env.F2000X_DESIGNWARE_VER}}
    export PATH=$DESIGNWARE_HOME/bin:$PATH
    export UVM_HOME=<user_path>/synopsys/vcsmx/${{env.F2000X_SIM_VCS_VER_S}}/linux64/rhel/etc/uvm
    export VCS_HOME=<user_path>/synopsys/vcsmx/${{env.F2000X_SIM_VCS_VER_S}}/linux64/rhel
    export PATH=$VCS_HOME/bin:$PATH
    export VERDIR=$OFS_ROOTDIR/verification
    export VIPDIR=$VERDIR

## QuestaSIM Verification Tools
    export MTI_HOME=<user_path>/mentor/questasim/${{env.F2000X_SIM_UVM_QS}}/linux64
    export PATH=$MTI_HOME/linux_x86_64/:$MTI_HOME/bin/:$PATH
    export QUESTA_HOME=$MTI_HOME

<br>

## **6 Running a UVM Simulation Test and Analysing Results**


## **6.1 Simulation**

The default simulator used in the simulation script is Synopsys VCS-MX. Users can refer to the options and adopt the options for other simulators. The script is a makefile that calls vlogan, vcs and simv for compilation, elaboration and simulation, respectively.

## **6.2 File Structure**

After cloning the repo, the verification and ofs-common directories contain all UVM verification related files. The directory structure is shown in Figure 4 below.

![](images/ofs-uvm_directory_structure.png)

**Figure 4 UVM Verification Directory File Structure**

ofs-f2000x-pl/verification/testbench has a testbench, uvm env, virtual sequencer, RAL etc. 

ofs-f2000x-pl/tests contains all uvm tests and sequences. 

Users can run the simulation under "ofs-f2000x-pl/verification/scripts" directory and the simulation result is outputted to a "sim" directory for Synopsys VCS or sim_msim for Questasim.


The simulation result folder is named after the test name with increasing suffix number. If user runs the same test multiple times, the suffix is incremented by 1 each time.

## **6.3 UVM Test Suite**


The UVM environment contains a variety of tests that have been developed to test out the FIM portion of OFS.

The table below has four columns which describe the "Test Name", "DUT Scope", "Test Scenario" and the "Checking Criteria".

Tests are located at ofs-f2000x-pl/ofs-common/verification/fpga_family/agilex/tests

<table>
    <thead>
        <tr>
            <th>Test Name</th>
            <th>DUT Scope</th>
            <th>Test Scenario</th>
            <th>Checking Criteria</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>afu_mmio_flr_pf0_test</td>
            <td>PF0 FLR Reset</td>
            <td>Apply FLR Reset for PF0 and deassert.
                Initiate MMIO transactions for all PFs. Make sure all completions are sent/received and no pending transactions are seen. Apply FLR Reset for PF0 and deassert. Initiate mmio access and ensure all PFs CSR access are working fine</td>
            <td>Initiate mmio access before and after FLR Reset and ensure all PF/VFs CSR access are working fine</td>
        </tr>
        <tr>
            <td>afu_mmio_flr_pf0_vf0_test</td>
            <td>PF0_VF0_FLR Reset</td>
            <td>Apply FLR Reset for PF0_VF0 and deassert</td>
            <td>Initiate mmio access before and after FLR Reset and ensure all PF/VFs CSR       access are working fine</td>
        </tr>
        <tr>
            <td>afu_mmio_flr_pf0_vf1_test</td>
            <td>PF0_VF1_FLR Reset</td>
            <td>Apply FLR Reset for PF0_VF1 and deassert</td>
            <td>Initiate mmio access before and after FLR Reset and ensure all PF/VFs CSR access are working fine</td>
        </tr>
        <tr>
            <td>afu_mmio_flr_pf0_vf2_test</td>
            <td>PF0_VF2_FLR Reset</td>
            <td>Apply FLR Reset for PF0_VF2 and deassert</td>
            <td>Initiate mmio access before and after FLR Reset and ensure all PF/VFs CSR access are working fine</td>
        </tr>
        <tr>
            <td>afu_mmio_flr_pf1_vf0_test</td>
            <td>PF1_VF0_FLR Reset</td>
            <td>Apply FLR Reset for PF1_VF0 and deassert</td>
            <td>Initiate mmio access before and after FLR Reset and ensure all PF/VFs CSR access are working fine</td>
        </tr>
        <tr>
            <td>afu_mmio_flr_pf2_test</td>
            <td>PF2 FLR Reset</td>
            <td>Apply FLR Reset for PF2 and deassert.
                Initiate MMIO transactions for all PFs. Make sure all completions are sent/received and no pending transactions are seen. Apply FLR Reset for PF2 and deassert. Initiate mmio access and ensure all PFs CSR access are working fine</td>
            <td>Initiate mmio access before and after FLR Reset and ensure all PF/VFs CSR access are working fine</td>
        </tr>
        <tr>
            <td>afu_mmio_flr_pf3_test</td>
            <td>PF3 FLR Reset</td>
            <td>Apply FLR Reset for PF3 and deassert.
                Initiate MMIO transactions for all PFs. Make sure all completions are sent/received and no pending transactions are seen. Apply FLR Reset for PF3 and deassert. Initiate mmio access and ensure all PFs CSR access are working fine</td>
            <td>Initiate mmio access before and after FLR Reset and ensure all PF/VFs CSR access are working fine</td>
        </tr>
        <tr>
            <td>afu_mmio_flr_pf4_test</td>
            <td>PF4 FLR Reset</td>
            <td>Apply FLR Reset for PF4 and deassert.
                Initiate MMIO transactions for all PFs. Make sure all completions are sent/received and no pending transactions are seen. Apply FLR Reset for PF4 and deassert. Initiate mmio access and ensure all PFs CSR access are working fine</td>
            <td>Initiate mmio access before and after FLR Reset and ensure all PF/VFs CSR access are working fine</td>
        </tr>
       <tr>
            <td>afu_stress_5bit_tag_test</td>
            <td>AFU-StressAFU-Stress</td>
            <td>To check the AFU Stress by sending traffic with 5bit tag from all PF/VF. i.e Send traffic on HE-LPK/HE-MEM and initiating MMIO access to other PF/VFs</td>
            <td>Data checking</td>
       </tr>
       <tr>
            <td>afu_stress_8bit_tag_test</td>
            <td>AFU-Stress</td>
            <td>To check the AFU Stress by sending traffic with 5bit tag from all PF/VF. i.e Send traffic on HE-LPK/HE-MEM and initiating MMIO access to other PF/VFs</td>
            <td>Data checking</td>
       </tr>
        <tr>
            <td>afu_stress_test</td>
            <td>AFU-Stress</td>
            <td>1. Initiate transactions to all the supported PF/VF from PCIE VIP and ensure that traffic is sent to all blocks of the AFU.<br>
                2. Ensure that CE/HE-LB/HE-MEM/HSSI/BPF/FME are seeing traffic.<br>
                3. Ensure that HE-LB/HE-MEM/CE sends DMWR/DMRD requests to PCIE VIP.<br>
                4. Ensure the Mux/DeMux blocks is able to handle the traffic based on the PF's/VF's and proper muxing/demuxing happens.<br></td>
            <td>Data checking</td>
        </tr>
        <tr>
            <td>bar_32b_test</td>
            <td>PCIe MMIO Path</td>
            <td>Set the BAR values to 32bit and test mmio access</td>
            <td>BAR address, Register Base Offset</td>
        </tr>
        <tr>
            <td>bar_64b_test</td>
            <td>PCIe MMIO Path</td>
            <td>Set the BAR values to 64bit and test mmio access</td>
            <td>BAR address, Register Base Offset</td>
        </tr>
        <tr>
            <td>dfh_walking_test</td>
            <td>DFH</td>
            <td>DFH walking</td>
            <td>offset checking, eol checking -> tb</td>
        </tr>
        <tr>
            <td>emif_csr_test</td>
            <td>EMIF</td>
            <td>CSR access</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>fme_csr_test</td>
            <td>FME CSR</td>
            <td>CSR accesses</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>fme_err_intr_test</td>
            <td>Interrupt</td>
            <td>FME Interrupt request using FME ERROR assertion</td>
            <td>Test checks for interrupt assertion, deassertion, mask feature, PBA bits and MSIX host memory data integrity through backdoor memory read</td>
        </tr>
        <tr>
            <td>fme_intr_test</td>
            <td>Interrupt</td>
            <td>FME interrupt request using RAS ERROR assertion</td>
            <td>Test checks for interrupt assertion, deassertion, mask feature, PBA bits and MSIX host memory data integrity through backdoor memory read</td>
        </tr>
        <tr>
            <td>fme_multi_err_intr_test</td>
            <td>Interrupt</td>
            <td>FME interrupt request using RAS ERROR and FME ERROR assertion</td>
            <td>Test checks for interrupt assertion, deassertion, mask feature, PBA bits and MSIX host memory data integrity through backdoor memory read plus verifying interrupt requests generated from FME and RAS ERROR bits</td>
        </tr>
        <tr>
            <td>he_hssi_csr_test</td>
            <td>HE-HSSI</td>
            <td>CSR accesses</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>he_hssi_rx_lpbk_25G_10G_test</td>
            <td>HE-HSSI</td>
            <td>Sending back to back ethernet data traffic with 25G speed on HSSI RX Port0-7 lanes using Ethernet VIPs</td>
            <td>Enable the loopback mode in HE-HSSI and compare the pkts recived on HSSI TX Port(DATA CHECKING)</td>
        </tr>
        <tr>
            <td>he_hssi_tx_lpbk_P0_test</td>
            <td>HE-HSSI</td>
            <td>Send back to back traffic with 25G speed on HSSI TX Port0  lanes using Traffic generator registers</td>
            <td>Check the CRC errors on loopback packets on Traffic Monitor Registers</td>
        </tr>
        <tr>
            <td>he_hssi_tx_lpbk_P1_test</td>
            <td>HE-HSSI</td>
            <td>Send back to back traffic with 25G speed on HSSI TX Port1 lanes using Traffic generator registers</td>
            <td>Check the CRC errors on loopback packets on Traffic Monitor Registers</td>
        </tr>
        <tr>
            <td>he_hssi_tx_lpbk_P2_test</td>
            <td>HE-HSSI</td>
            <td>Send back to back traffic with 25G speed on HSSI TX Port2 lanes using Traffic generator registers</td>
            <td>Check the CRC errors on loopback packets on Traffic Monitor Registers</td>
        </tr>
        <tr>
            <td>he_hssi_tx_lpbk_P3_test</td>
            <td>HE-HSSI</td>
            <td>Send back to back traffic with 25G speed on HSSI TX Port3 lanes using Traffic generator registers</td>
            <td>Check the CRC errors on loopback packets on Traffic Monitor Registers</td>
        </tr>
        <tr>
            <td>he_hssi_tx_lpbk_P4_test</td>
            <td>HE-HSSI</td>
            <td>Send back to back traffic with 25G speed on HSSI TX Port4 lanes using Traffic generator registers</td>
            <td>Check the CRC errors on loopback packets on Traffic Monitor Registers</td>
        </tr>
        <tr>
            <td>he_hssi_tx_lpbk_P5_test</td>
            <td>HE-HSSI</td>
            <td>Send back to back traffic with 25G speed on HSSI TX Port5 lanes using Traffic generator registers</td>
            <td>Check the CRC errors on loopback packets on Traffic Monitor Registers</td>
        </tr>
        <tr>
            <td>he_hssi_tx_lpbk_P6_test</td>
            <td>HE-HSSI</td>
            <td>Send back to back traffic with 25G speed on HSSI TX Port6 lanes using Traffic generator registers</td>
            <td>Check the CRC errors on loopback packets on Traffic Monitor Registers</td>
        </tr>
        <tr>
            <td>he_hssi_tx_lpbk_P7_test</td>
            <td>HE-HSSI</td>
            <td>Send back to back traffic with 25G speed on HSSI TX Port7 lanes using Traffic generator registers</td>
            <td>Check the CRC errors on loopback packets on Traffic Monitor Registers</td>
        </tr>
        <tr>
            <td>he_lpbk_cont_test</td>
            <td>HE-LPBK</td>
            <td>Continuous mode/LPBK mode, random num_lines, addresses, req_len</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>he_lpbk_csr_test</td>
            <td>HE-LPBK</td>
            <td>CSR accesses</td>
            <td>data checking</td>
        </tr>
         <tr>
            <td>he_lpbk_flr_rst_test</td>
            <td>HE-LPBK</td>
            <td>FLR RST is generated in HE_LPBK access</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_lpbk_long_rst_test</td>
            <td>HE-LPBK</td>
            <td>Multiple iterations of he_lpb_seq with soft reset HE-LB in middle</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_lpbk_long_test</td>
            <td>HE-LPBK</td>
            <td>Multiple iterations of he_lpb_seq with STOP HE-LB in middle</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_lpbk_multi_user_intr_test</td>
            <td>HE-LPBK</td>
            <td>generate user HE_LB interrupt</td>
            <td>interrupt checking</td>
        </tr>
        <tr>
            <td>he_lpbk_rd_cont_test</td>
            <td>HE-LPBK</td>
            <td>Read only mode/ Continuous mode. Randomize num_lines, addresses, req_len</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>he_lpbk_rd_test</td>
            <td>HE-LPBK</td>
            <td>Read only mode. Randomize num_lines, addresses, req_len</td>
            <td>counter checking</td>
        </tr>
        <tr>
            <td>he_lpbk_reqlen16_test</td>
            <td>HE-LPBK</td>
            <td>To check the behavior of HE_LPK block when req_length 16 and num_lines set to 1024 Cache lines in Loopback mode</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_lpbk_reqlen1_test</td>
            <td>HE-LPBK</td>
            <td>Loopback mode. 128 CLs, req_len = 1CL, random addresses</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_lpbk_reqlen2_test</td>
            <td>HE-LPBK</td>
            <td>Loopback mode. 128 CLs, req_len = 2CL, random addresses</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_lpbk_reqlen4_test</td>
            <td>HE-LPBK</td>
            <td>Loopback mode. 128 CLs, req_len = 4CL, random addresses</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_lpbk_reqlen8_test</td>
            <td>HE-LPBK</td>
            <td>Loopback mode. 128 CLs, req_len = 8CL, random addresses</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_lpbk_rst_in_middle_test</td>
            <td>PCIe MMIO Path</td>
            <td>Set HE_LPK in  all the modes randomly and iterate the transactions in loop. At the end of every loop assert the Soft reset in the middle of the transactions</td>
            <td>Register Base Offset</td>
        </tr>
        <tr>
            <td>he_lpbk_test</td>
            <td>HE-LPBK</td>
            <td>Loopback mode.  Randomize num_lines, addresses, req_len</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_lpbk_thruput_contmode_test</td>
            <td>HE-LPBK</td>
            <td>Continuous mode, Read/Write mode. 50/50. Randomize num_lines, addresses, req_len</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>he_lpbk_thruput_test</td>
            <td>HE-LPBK</td>
            <td>Read/Write mode. 50/50. Randomize num_lines, addresses, req_len</td>
            <td>counter checking</td>
        </tr>
        <tr>
            <td>he_lpbk_wr_cont_test</td>
            <td>HE-LPBK</td>
            <td>Write only mode/Continuous mode. Randomize num_lines, addresses, req_len</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>he_lpbk_wr_test</td>
            <td>HE-LPBK</td>
            <td>Write only mode. Randomize num_lines, addresses, req_len</td>
            <td>counter checking</td>
        </tr>
        <tr>
            <td>he_mem_cont_test</td>
            <td>HE-MEM</td>
            <td>Continuous mode/LPBK mode, random num_lines, addresses, req_len</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_mem_csr_test</td>
            <td>HE-MEM</td>
            <td>CSR accesses</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>he_mem_lpbk_long_rst_test</td>
            <td>HE-MEM</td>
            <td>Multiple iterations of he_lpb_seq with soft reset HE-LB in middle</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_mem_lpbk_long_test</td>
            <td>HE-MEM</td>
            <td>Multiple iterations of he_lpb_seq with STOP HE-LB in middle</td>
            <td>data checking, counter checking</td>
        </tr>
          <tr>
            <td>he_mem_lpbk_reqlen16_test</td>
            <td>HE-MEM</td>
            <td>To check the behavior of HE_LPK block when req_length 16 and num_lines set to 1024 Cache lines in Loopback mode</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_mem_lpbk_reqlen1_test</td>
            <td>HE-MEM</td>
            <td>Loopback mode. 128 CLs, req_len = 1CL, random addresses</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_mem_lpbk_reqlen2_test</td>
            <td>HE-MEM</td>
            <td>Loopback mode. 128 CLs, req_len = 2CL, random addresses</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_mem_lpbk_reqlen4_test</td>
            <td>HE-MEM</td>
            <td>Loopback mode. 128 CLs, req_len = 4CL, random addresses</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_mem_lpbk_reqlen8_test</td>
            <td>HE-MEM</td>
            <td>Loopback mode. 128 CLs, req_len = 8CL, random addresses</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_mem_lpbk_test</td>
            <td>HE-MEM</td>
            <td>Loopback mode.  Randomize num_lines, addresses, req_len</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_mem_multi_user_intr_test</td>
            <td>Interrupt</td>
            <td>Back to back multiple User interrupt request from HE MEM</td>
            <td>Test checks for interrupt assertion, deassertion, mask feature, PBA bits and MSIX host memory data integrity through backdoor memory read for multiple back to back request</td>
        </tr>
        <tr>
            <td>he_mem_rd_cont_test</td>
            <td>HE-MEM</td>
            <td>Read only mode/Continuous mode. Randomize num_lines, addresses, req_len</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_mem_rd_test</td>
            <td>HE-MEM</td>
            <td>Read only mode. Randomize num_lines, addresses, req_len</td>
            <td>counter checking</td>
        </tr>
        <tr>
            <td>he_mem_thruput_contmode_directed_test</td>
            <td>HE-MEM</td>
            <td>Set HE_MEM in Thrput Continuous mode and test</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_mem_thruput_contmode_test</td>
            <td>HE-MEM</td>
            <td>Continuous mode, Read/Write mode. 50/50. Randomize num_lines, addresses, req_len</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_mem_thruput_test</td>
            <td>HE-MEM</td>
            <td>Read/Write mode. 50/50. Randomize num_lines, addresses, req_len</td>
            <td>counter checking</td>
        </tr>
        <tr>
            <td>he_mem_user_intr_test</td>
            <td>Interrupt</td>
            <td>FME interrupt request using RAS ERROR and FME ERROR assertion</td>
            <td>Test checks for interrupt assertion, deassertion, mask feature, PBA bits and MSIX host memory data integrity through backdoor memory read plus verifying interrupt requests generated from FME and RAS ERROR bits</td>
        </tr>
        <tr>
            <td>he_mem_wr_cont_test</td>
            <td>HE-MEM</td>
            <td>Write only mode/Continuous mode. Randomize num_lines, addresses, req_len</td>
            <td>data checking, counter checking</td>
        </tr>
        <tr>
            <td>he_mem_wr_test</td>
            <td>HE-MEM</td>
            <td>Write only mode. Randomize num_lines, addresses, req_len</td>
            <td>counter checkingt</td>
        </tr>
        <tr>
            <td>he_random_test</td>
            <td>All HEs</td>
            <td>Enable all HEs and randomize modes</td>
            <td>data checking if in lpbk mode, counter checking</td>
        </tr>
        <tr>
            <td>helb_rd_1cl_test</td>
            <td>Performance</td>
            <td>HE-LB; ReqLen = 1CL; 1024 CLs; Read only mode</td>
            <td>Measure the performance</td>
        </tr>
        <tr>
            <td>helb_rd_2cl_test</td>
            <td>Performance</td>
            <td>HE-LB; ReqLen = 2CL; 1024 CLs; Read only mode</td>
            <td>Measure the performance</td>
        </tr>
        <tr>
            <td>helb_rd_4cl_test</td>
            <td>Performance</td>
            <td>HE-LB; ReqLen = 4CL; 1024 CLs; Read only mode</td>
            <td>Measure the performance</td>
        </tr>
        <tr>
            <td>helb_thruput_1cl_test</td>
            <td>Performance</td>
            <td>HE-LB; ReqLen = 1CL; 1024 CLs; Thruput mode</td>
            <td>Measure the performance</td>
        </tr>
        <tr>
            <td>helb_thruput_2cl_test</td>
            <td>Performance</td>
            <td>HE-LB; ReqLen = 2CL; 1024 CLs; Thruput mode</td>
            <td>Measure the performance</td>
        </tr>
        <tr>
            <td>helb_thruput_4cl_5bit_tag_test</td>
            <td>Performance</td>
            <td>Set HE_LPK in thruput mode and send traffic with req len 4 and num_lines set to 1024. Measure the Read/Write performance</td>
            <td>Measure the performance</td>
        </tr>
        <tr>
            <td>helb_thruput_4cl_8bit_tag_test</td>
            <td>Performance</td>
            <td>Set HE_LPK in thruput mode and send traffic with req len 4 and num_lines set to 1024. Measure the Read/Write performance</td>
            <td>Measure the performance</td>
        </tr>
        <tr>
            <td>helb_thruput_4cl_test</td>
            <td>Performance</td>
            <td>HE-LB; ReqLen = 4CL; 1024 CLs; Thruput mode</td>
            <td>Measure the performance</td>
        </tr>
        <tr>
            <td>helb_wr_1cl_test</td>
            <td>Performance</td>
            <td>HE-LB; ReqLen = 1CL; 1024 CLs; Write only mode</td>
            <td>Measure the performance</td>
        </tr>
        <tr>
            <td>helb_wr_2cl_test</td>
            <td>Performance</td>
            <td>HE-LB; ReqLen = 2CL; 1024 CLs; Write only mode</td>
            <td>Measure the performance</td>
        </tr>
        <tr>
            <td>helb_wr_4cl_test</td>
            <td>Performance</td>
            <td>HE-LB; ReqLen = 4CL; 1024 CLs; Write only mode</td>
            <td>Measure the performance</td>
        </tr>
        <tr>
            <td>hssi_ss_test</td>
            <td>HSSI</td>
            <td>CSR accesses</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>malformedtlp_pcie_rst_test</td>
            <td>Protocol Checker</td>
            <td>generate mllformed TLP protocol error and initiate pcie reset to clear the error</td>
            <td>Check for error</td>
        </tr>
        <tr>
            <td>malformedtlp_test</td>
            <td>Protocol Checker</td>
            <td>Checks for different PCIe Protocol error generation (upstram/downstream) and check the clear mechanism of AFU for these detected protocol errors.<br>
                1. Apply the error.<br>
                2. Wait 5us 1us<br>
                3. Set the port reset bit true and then false again (within 1us) (You will not be able to perform a read-modify-write because F's will be returned on reads. Write a 0x5 to set and a 0x4 to clear).<br>
                4. Wait 124us 135us (or 7.5us 28us if MMIO_TIMEOUT_CYCLES is 512.)<br>
                5. Read bit 31 of the AFU_INTF_ERROR, BlockingTraffic. If it is set it means that we did not wait long enough in step 4.<br>
                6. Read the AFU_INTF_ERROR  register, Be sure only the expected error(s) are set.<br>
                7. Read the AFU_INTF_FIRST_ERROR CSR. Be sure only one error bit is set and it is the expected one.<br>
                8. Clear the errors in the AFU_INTF_ERROR CSR by writing one to the bits that are set.<br>
                9. Read the AFU_INTF_FIRST_ERROR CSR. Be sure all bits are cleared</td>
            <td>1.Check AFU_INTF_ERROR and AFU_INTF_FIRST_ERROR register is getting set with correct error vector.<br>
                2.After clearing the error register ,check if normal transcation are completing.</td>
        </tr>
        <tr>
            <td>MaxTagError_test</td>
            <td>Protocol Checker</td>
            <td>Checks for different PCIe Protocol error generation (upstram/downstream) and check the clear mechanism of AFU for these detected protocol errors.<br>
                1. Apply the error.<br>
                2. Wait 5us 1us<br>
                3. Set the port reset bit true and then false again (within 1us) (You will not be able to perform a read-modify-write because F's will be returned on reads. Write a 0x5 to set and a 0x4 to clear).<br>
                4. Wait 124us 135us (or 7.5us 28us if MMIO_TIMEOUT_CYCLES is 512.)<br>
                5. Read bit 31 of the AFU_INTF_ERROR, BlockingTraffic. If it is set it means that we did not wait long enough in step 4.<br>
                6. Read the AFU_INTF_ERROR  register, Be sure only the expected error(s) are set.<br>
                7. Read the AFU_INTF_FIRST_ERROR CSR. Be sure only one error bit is set and it is the expected one.<br>
                8. Clear the errors in the AFU_INTF_ERROR CSR by writing one to the bits that are set.<br>
                9. Read the AFU_INTF_FIRST_ERROR CSR. Be sure all bits are cleared</td>
            <td>1.Check AFU_INTF_ERROR and AFU_INTF_FIRST_ERROR register is getting set with correct error vector.<br>
                2.After clearing the error register ,check if normal transactions are completing.</td>
        </tr> 
        <tr>
            <td>mem_tg_csr_test</td>
            <td>MEM-TG</td>
            <td>CSR access</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>mem_tg_traffic_gen_test</td>
            <td>MEM-TG</td>
            <td>This test checks the MEM_TG traffic generator flow </td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>mini_smoke_test</td>
            <td>All HEs</td>
            <td>shorter simpler version of random test for turn-in sanity check</td>
            <td>data checking if in lpbk mode, counter checking</td>
        </tr>
        <tr>
            <td>mix_intr_test</td>
            <td>Interrupt</td>
            <td>Mix interrupt testcase to send multiple FME and User interrupt request simultaneously</td>
            <td>Test checks for interrupt assertion, deassertion, mask feature, PBA bits and MSIX host memory data integrity through backdoor memory read plus verifying interrupt requests through different sources - FME and HE-MEM modules</td>
        </tr>
        <tr>
            <td>mmio_pcie_mrrs_128B_mps_128B_test</td>
            <td>PCIe - Max Payload/Max Read Req Size</td>
            <td>Random length mmio Write</td>
            <td>Checking valid possible combination of MPS & MRRS</td>
        </tr>
        <tr>
            <td>mmio_pcie_mrrs_128B_mps_256B_test</td>
            <td>PCIe - Max Payload/Max Read Req Size</td>
            <td>Random length mmio Write</td>
            <td>Checking valid possible combination of MPS & MRRS</td>
        </tr>
        <tr>
            <td>mmio_pcie_mrrs_256B_mps_128B_test</td>
            <td>PCIe - Max Payload/Max Read Req Size</td>
            <td>Random length mmio Write</td>
            <td>Checking valid possible combination of MPS & MRRS</td>
        </tr>
        <tr>
            <td>mmio_pcie_mrrs_256B_mps_256B_test</td>
            <td>PCIe - Max Payload/Max Read Req Size</td>
            <td>Random length mmio Read</td>
            <td>Checking valid possible combination of MPS & MRRS</td>
        </tr>
        <tr>
            <td>mmio_stress_nonblocking_test</td>
            <td>PF/VF Mux/Demux</td>
            <td>Stressing MMIO on PF/VF Mux/Demux with non-blocking MMIO reads</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>mmio_stress_test</td>
            <td>PF/VF Mux/Demux</td>
            <td>Stressing MMIO on PF/VF Mux/Demux</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>mmio_test</td>
            <td>PCIe MMIO Path</td>
            <td>MMIO targeting PF0(ST2MM, FME, PMCI, QSFP, HSSI SS), PF1, PF2,PF3, PF4, PF1.VF1, PF1.VF2</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>mmio_unimp_test</td>
            <td>PCIe MMIO Path</td>
            <td>MMIO acccess to unimplemented addresses</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>MMIODataPayloadOverrun_test</td>
            <td>Protocol Checker</td>
            <td>Checks for different PCIe Protocol error generation (upstram/downstream) and check the clear mechanism of AFU for these detected protocol errors.<br>
                1. Apply the error.<br>
                2. Wait 5us 1us<br>
                3. Set the port reset bit true and then false again (within 1us) (You will not be able to perform a read-modify-write because F's will be returned on reads. Write a 0x5 to set and a 0x4 to clear).<br>
                4. Wait 124us 135us (or 7.5us 28us if MMIO_TIMEOUT_CYCLES is 512.)<br>
                5. Read bit 31 of the AFU_INTF_ERROR, BlockingTraffic. If it is set it means that we did not wait long enough in step 4.<br>
                6. Read the AFU_INTF_ERROR  register, Be sure only the expected error(s) are set.<br>
                7. Read the AFU_INTF_FIRST_ERROR CSR. Be sure only one error bit is set and it is the expected one.<br>
                8. Clear the errors in the AFU_INTF_ERROR CSR by writing one to the bits that are set.<br>
                9. Read the AFU_INTF_FIRST_ERROR CSR. Be sure all bits are cleared</td>
            <td>1.Check AFU_INTF_ERROR and AFU_INTF_FIRST_ERROR register is getting set with correct error vector.<br>
                2.After clearing the error register ,check if normal transcation are completing.</td>
        </tr>              
        <tr>
            <td>MMIOInsufficientData_test</td>
            <td>Protocol Checker</td>
            <td>Checks for different PCIe Protocol error generation (upstram/downstream) and check the clear mechanism of AFU for these detected protocol errors.<br>
                1. Apply the error.<br>
                2. Wait 5us 1us<br>
                3. Set the port reset bit true and then false again (within 1us) (You will not be able to perform a read-modify-write because F's will be returned on reads. Write a 0x5 to set and a 0x4 to clear).<br>
                4. Wait 124us 135us (or 7.5us 28us if MMIO_TIMEOUT_CYCLES is 512.)<br>
                5. Read bit 31 of the AFU_INTF_ERROR, BlockingTraffic. If it is set it means that we did not wait long enough in step 4.<br>
                6. Read the AFU_INTF_ERROR  register, Be sure only the expected error(s) are set.<br>
                7. Read the AFU_INTF_FIRST_ERROR  CSR. Be sure only one error bit is set and it is the expected one.<br>
                8. Clear the errors in the AFU_INTF_ERROR CSR by writing one to the bits that are set.<br>
                9. Read the AFU_INTF_FIRST_ERROR  CSR. Be sure all bits are cleared</td>
            <td>1.Check AFU_INTF_ERROR and AFU_INTF_FIRST_ERROR register is getting set with correct error vector.<br>
                2.After clearing the error register ,check if normal transcation are completing.</td>
        </tr>              
        <tr>
            <td>MMIOTimedout_test</td>
            <td>Protocol Checker</td>
            <td>Checks for different PCIe Protocol error generation (upstram/downstream) and check the clear mechanism of AFU for these detected protocol errors.<br>
                1. Apply the error.<br>
                2. Wait 5us 1us<br>
                3. Set the port reset bit true and then false again (within 1us) (You will not be able to perform a read-modify-write because F's will be returned on reads. Write a 0x5 to set and a 0x4 to clear).<br>
                4. Wait 124us 135us (or 7.5us 28us if MMIO_TIMEOUT_CYCLES is 512.)<br>
                5. Read bit 31 of the AFU_INTF_ERROR, BlockingTraffic. If it is set it means that we did not wait long enough in step 4.<br>
                6. Read the AFU_INTF_ERROR  register, Be sure only the expected error(s) are set.<br>
                7. Read the AFU_INTF_FIRST_ERROR  CSR. Be sure only one error bit is set and it is the expected one.<br>
                8. Clear the errors in the AFU_INTF_ERROR CSR by writing one to the bits that are set.<br>
                9. Read the AFU_INTF_FIRST_ERROR  CSR. Be sure all bits are cleared</td>
            <td>1.Check AFU_INTF_ERROR and AFU_INTF_FIRST_ERROR register is getting set with correct error vector.<br>
                2.After clearing the error register ,check if normal transcation are completing.</td>
        </tr>    
        <tr>
            <td>pcie_csr_test</td>
            <td>PCIESS</td>
            <td>Earlier msix registers were in fme block but now it has moved from fme to pciess. Hence coded a seperate test for msix</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>pcie_pmci_mctp_multi_vdm_test</td>
            <td>MCTP</td>
            <td>Vendor specific messaging capability</td>
            <td>MCTP PCIe VDM multiple packets received from PMCI controller over APF and BPF to PCIe HIA subsystem</td>
        </tr>
        <tr>
            <td>pcie_pmci_mctp_vdm_test</td>
            <td>MCTP</td>
            <td>Vendor specific messaging capability</td>
            <td>MCTP PCIe VDM (Vendor Defined Message) single packet received from PCIe HIA subsystem to PMCI controller over APF and BPF via AXI4-lite memory write request</td>
        </tr>
        <tr>
            <td>pmci_csr_test</td>
            <td>PMCI CSR</td>
            <td>CSR accesses</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>pmci_fme_csr_test</td>
            <td>PMCI FME CSR</td>
            <td>CSR accesses</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>pmci_pcie_mctp_multi_vdm_test</td>
            <td>MCTP</td>
            <td>Vendor specific messaging capability</td>
            <td>MCTP PCIe VDM multiple packets received from PMCI controller over APF and BPF to PCIe HIA subsystem</td>
        </tr>
        <tr>
            <td>pmci_pcie_mctp_vdm_test</td>
            <td>MCTP</td>
            <td>Vendor specific messaging capability</td>
            <td>MCTP PCIe VDM single packet received from PMCI controller over APF and BPF to PCIe HIA subsystem</td>
        </tr>
        <tr>
            <td>pmci_pciess_csr_test</td>
            <td>PMCI PCIESS CSR</td>
            <td>CSR accesses</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>pmci_qsfp_csr_test</td>
            <td>PMCI QSFP CSR</td>
            <td>CSR accesses</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>port_gasket_csr_test</td>
            <td>PORT GASKET</td>
            <td>CSR accesses</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>qsfp_csr_test</td>
            <td>QSFP</td>
            <td>CSR accesses</td>
            <td>data checking</td>
        </tr>
        <tr>
            <td>TxMWrDataPayloadOverrun_test</td>
            <td>Protocol Checker</td>
            <td>Checks for different PCIe Protocol error generation (upstram/downstream) and check the clear mechanism of AFU for these detected protocol errors.<br>
                1. Apply the error.<br>
                2. Wait 5us 1us<br>
                3. Set the port reset bit true and then false again (within 1us) (You will not be able to perform a read-modify-write because F's will be returned on reads. Write a 0x5 to set and a 0x4 to clear).<br>
                4. Wait 124us 135us (or 7.5us 28us if MMIO_TIMEOUT_CYCLES is 512.)<br>
                5. Read bit 31 of the AFU_INTF_ERROR, BlockingTraffic. If it is set it means that we did not wait long enough in step 4.<br>
                6. Read the AFU_INTF_ERROR  register, Be sure only the expected error(s) are set.<br>
                7. Read the AFU_INTF_FIRST_ERROR CSR. Be sure only one error bit is set and it is the expected one.<br>
                8. Clear the errors in the AFU_INTF_ERROR CSR by writing one to the bits that are set.<br>
                9. Read the AFU_INTF_FIRST_ERROR CSR. Be sure all bits are cleared</td>
            <td>1.Check AFU_INTF_ERROR and AFU_INTF_FIRST_ERROR register is getting set with correct error vector.<br>
                2.After clearing the error register ,check if normal transcation are completing.</td>
        </tr> 
        <tr>
            <td>TxMWrInsufficientData_test</td>
            <td>Protocol Checker</td>
            <td>Checks for different PCIe Protocol error generation (upstram/downstream) and check the clear mechanism of AFU for these detected protocol errors.<br>
                1. Apply the error.<br>
                2. Wait 5us 1us<br>
                3. Set the port reset bit true and then false again (within 1us) (You will not be able to perform a read-modify-write because F's will be returned on reads. Write a 0x5 to set and a 0x4 to clear).<br>
                4. Wait 124us 135us (or 7.5us 28us if MMIO_TIMEOUT_CYCLES is 512.)<br>
                5. Read bit 31 of the AFU_INTF_ERROR, BlockingTraffic. If it is set it means that we did not wait long enough in step 4.<br>
                6. Read the AFU_INTF_ERROR  register, Be sure only the expected error(s) are set.<br>
                7. Read the AFU_INTF_FIRST_ERROR CSR. Be sure only one error bit is set and it is the expected one.<br>
                8. Clear the errors in the AFU_INTF_ERROR CSR by writing one to the bits that are set.<br>
                9. Read the AFU_INTF_FIRST_ERROR CSR. Be sure all bits are cleared</td>
            <td>1.Check AFU_INTF_ERROR and AFU_INTF_FIRST_ERROR register is getting set with correct error vector.<br>
                2.After clearing the error register ,check if normal transcation are completing.</td>
        </tr> 
        <tr>
            <td>uart_intr_test</td>
            <td>UART Checking</td>
            <td>Generates UART interrupt</td>
            <td>Check interrupt</td>
        </tr>
        <tr>
            <td>UnexpMMIORspErr_test</td>
            <td>Protocol Checker</td>
            <td>Checks for different PCIe Protocol error generation (upstram/downstream) and check the clear mechanism of AFU for these detected protocol errors.<br>
                1. Apply the error.<br>
                2. Wait 5us 1us<br>
                3. Set the port reset bit true and then false again (within 1us) (You will not be able to perform a read-modify-write because F's will be returned on reads. Write a 0x5 to set and a 0x4 to clear).<br>
                4. Wait 124us 135us (or 7.5us 28us if MMIO_TIMEOUT_CYCLES is 512.)<br>
                5. Read bit 31 of the AFU_INTF_ERROR, BlockingTraffic. If it is set it means that we did not wait long enough in step 4.<br>
                6. Read the AFU_INTF_ERROR  register, Be sure only the expected error(s) are set.<br>
                7. Read the AFU_INTF_FIRST_ERROR CSR. Be sure only one error bit is set and it is the expected one.<br>
                8. Clear the errors in the AFU_INTF_ERROR CSR by writing one to the bits that are set.<br>
                9. Read the AFU_INTF_FIRST_ERROR CSR. Be sure all bits are cleared</td>
            <td>1.Check AFU_INTF_ERROR and AFU_INTF_FIRST_ERROR register is getting set with correct error vector.<br>
                2.After clearing the error register ,check if normal transcation are completing.</td>
        </tr> 
        <tr>
            <td>vdm_err_vid_test</td>
            <td>Vendor ID check</td>
            <td>generate a packet with undefined Vendor-ID from Host to PMCI_SS</td>
            <td>ID check</td>
        </tr>
</tr>
     </tbody>
</table>   

<br><br>

The next section describes how to compile and build the UVM environment prior to running each UVM test and analyinsg the results in the log files 

## **6.4 IP Compile**


## **Synopsys VCS**
To compile all IPs for the Synopsys VCS simulater:

        cd $VERDIR/scripts
    
        gmake -f Makefile_VCS.mk cmplib_adp
## **Questasim** (TBD)
To compile all IPs for the Questasim simulater:

        cd $VERDIR/scripts
    
        gmake -f Makefile_MSIM.mk cmplib_adp 

## **6.5 RTL & Test Bench Compile**


The RTL file list for compilation is located here: verification/scripts/rtl_comb.f

The TB file list for compilation is located here: verification/scripts/ver_list.f

## **Synopsys VCS**
To compile RTL and Testbench for the Synopsys VCS simulater

        cd $VERDIR/scripts
    
        gmake -f Makefile_VCS.mk build_adp DUMP=1
## **Questasim** (TBD)
To compile RTL and Testbench for the Questasim simulater

        cd $VERDIR/scripts
    
        gmake -f Makefile_MSIM.mk build_adp DUMP=1

## **6.6 IP and RTL & Test Bench Compile**


## **Synopsys VCS**
If the user wants to compile all IPs and RTL Testbench in one command for Synopsys VCS then follow the procedure below

        cd $VERDIR/scripts
    
        gmake -f Makefile_VCS.mk build_all DUMP=1
## **Questasim** (TBD)
If the user wants to compile all IPs and RTL Testbench in one command for Questasim then follow the procedure below

        cd $VERDIR/scripts
    
        gmake -f Makefile_MSIM.mk build_all DUMP=1

## **Synopsys VCS**
To run a simulation for Synopsys VCS:

        cd $VERDIR/scripts
    
        gmake -f Makefile_VCS.mk run TESTNAME=ofs_mmio_test DUMP=1
## **Questasim** (TBD)
To run a simulation for Questasim:

        cd $VERDIR/scripts
    
        gmake -f Makefile_MSIM.mk run TESTNAME=ofs_mmio_test DUMP=1 

## **Synopsys VCS**
To dump the waveform, "DUMP=1" must be added into the command line for Synopsys VCS build and simulation. 

        gmake -f Makefile_VCS.mk build_adp DUMP=1
    
        gmake -f Makefile_VCS.mk run TESTNAME=<test_case_name> DUMP=1
Or

        gmake -f Makefile_VCS.mk build_run TESTNAME=<test_case_name> DUMP=1

## **Questasim** (TBD)
To dump the waveform, "DUMP=1" must be added into the command line for Questasim build and simulation. 

        gmake -f Makefile_MSIM.mk build_adp DUMP=1
    
        gmake -f Makefile_MSIM.mk run TESTNAME=<test_case_name> DUMP=1
Or

        gmake -f Makefile_MSIM.mk build_run TESTNAME=<test_case_name> DUMP=1

There are some optimizations in the Table below for convenience if you want to bypass some commands for both Synopsys VCS and Questasim:

<table>
    <thead>
        <tr>
            <th>Command (Synopsys VCS)</th>
            <th>Command (Questasim)</th>
            <th>Details</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>gmake -f Makefile_VCS.mk build_all DUMP=1</td>
            <td>gmake -f Makefile_MSIM.mk build_all DUMP=1</td>                        
            <td>compile IP + compile RTL</td>        
        </tr>
        <tr>
            <td>gmake -f Makefile_VCS.mk build_run TESTNAME=<test_case_name> DUMP=1</td>
            <td>gmake -f Makefile_MSIM.mk build_run TESTNAME=<test_case_name> DUMP=1</td>
            <td>compile RTL + run test</td>        
        </tr>
        <tr>
            <td>gmake -f Makefile_VCS.mk do_it_all TESTNAME=<test_case_name> DUMP=1</td>
            <td>gmake -f Makefile_MSIM.mk do_it_all TESTNAME=<test_case_name> DUMP=1</td>
            <td>compile IP, RTL and run test</td>        
        </tr>
        <tr>
            <td>gmake -f Makefile_VCS.mk rundb TESTNAME=<test_case_name> DUMP=1</td>
            <td>gmake -f Makefile_MSIM.mk rundb TESTNAME=<test_case_name> DUMP=1</td>
            <td>run test in sim dir + over-writes content</td>        
        </tr>
</tr>
     </tbody>
</table>   

## **6.7 UVM Regression Test**


    cd $VERDIR/scripts
    
    python uvm_regress.py -l -n 8 -p adp -k top_pkg -s vcs -c none
    
    For Regression in VCS with top/test package, execute the following command 
        python uvm_regress.py -l -n 8 -p adp -k top_pkg -s vcs -c none
    
    Results are created in a sim directory ($VERDIR/sim) with individual testcase log dir
    
    For Regression in MSIM with top/test package, execute the following command 
        python uvm_regress.py -l -n 8 -p adp -k top_pkg -s msim -c none

   Results are created in a sim directory ($VERDIR/sim_msim) with individual testcase log dir

## **6.8 UVM Waveform and Transcript Analysis**


## **Synopsys VCS**
Running Synopsys VCS UVM tests will generate a ofs-f2000x-pl/verification/sim directory

    • All build time logs are located at ofs-f2000x-pl/verification/sim
    
    • Each testcase will have separate directory inside sim ofs-f2000x-pl/verification/sim/<test_case_name>

There are two tracker or log files that are available: runsim.log and trans.log. 

runsim.log is the simulation log file generated from Synopsys VCS. The test sequence prints useful information for debugging purpose, such as the base address for each function or block. For HE-LB and HE-MEM, key information such as SRC_ADDR, DST_ADDR, NUM_LINES, mode, req_len etc is printed out as shown in Figure 5

![](images/ofs-uvm_runsim_log.png)

**Figure 5 runsim.log**

trans.log is generated from PCIe host VIP. trans.log records all transaction information coming in or going out of the VIP. Users can find traffic direction(DIR), TLP type, Tag, Address or BDF, 3 or 4 dword header of the TLP as shown in Figure 6

![](images/ofs-uvm_trans_log.png)

**Figure 6 trans.log**

The waveform generated is named as "inter.vpd". To open the waveform, go to simulation result directory and run 

        dve -full64 -vpd inter.vpd &

## **Questasim** (TBD)
Running Questasim UVM tests will generate a ofs-f2000x-pl/verification/sim_msim directory

    • All build time logs are at ofs-f2000x-pl/verification/sim_msim
    
    • Each testcase will have separate directory inside sim ofs-f2000x-pl/verification/sim_msim/<test_case_name>

There are two tracker or log files that are available: runsim.log and trans.log. 

runsim.log is the simulation log file generated from Questasim. The test sequence prints useful information for debugging purpose, such as the base address for each function or block. For HE-LB and HE-MEM, key information such as SRC_ADDR, DST_ADDR, NUM_LINES, mode, req_len etc is printed out as shown in Figure 7

![](images/ofs-uvm_runsim_log.png)

**Figure 7 runsim.log**

trans.log is generated from PCIe host VIP. trans.log records all transaction information coming in or going out of the VIP. Users can find traffic direction(DIR), TLP type, Tag, Address or BDF, 3 or 4 dword header of the TLP as shown in Figure 8

![](images/ofs-uvm_trans_log.png)

**Figure 8 trans.log**

The waveform generated is named as "vsim.wlf". To open the waveform, go to simulation result directory and run 

        vsim -view vsim.wlf &   

## **6.9 UVM Coverage Analysis**


The following command allows to run a single testcase with coverage enabled

        gmake -f Makefile_VCS.mk cmplib_adp && gmake -f Makefile_VCS.mk build_adp DUMP=1 DEBUG=1 COV_FUNCTIONAL=1&& gmake -f Makefile_VCS.mk run TESTNAME=<TESTCASE-NAME> DUMP=1 DEBUG=1 COV_FUNCTIONAL=1 &

The following command shows how to merge and generate the coverage report

        urg -dir <$VERDIR/sim/simv.vdb> <$VERDIR/sim/regression.vdb> -format both -dbname <regression_database_name>

This will generate both urgreport directory and <regression_database_name>.vdb file Multiple regression.vdb from different regressions can be merged with the same command.
        
        e.g "urg -dir <path1_till_simv.vdb> <path1_till_regression.vdb> <path2_till_regression.vdb> -report <dir> -format both -dbname <dirname>"

The following commands shows how to launch DVE and check the coverage reports

    To open DVE of a single regression or testcase, execute:  
        
        dve -full64 -cov -covdir simv.vdb regression.vdb &
    
    To open DVE of a merged regression test, execute: 
    
        dve -full64 -cov -covdir <dirname.vdb> &

<br><br>

## **7 CSR Verification using UVM RAL**


### **7.1 Overview**

The UVM Register Layer provides a standard base class library that enable users to implement the object-oriented model to access the DUT registers and memories. The UVM Register Layer is also referred to as UVM Register Abstraction Layer (UVM RAL). Design registers can be accessed independently of the physical bus interface. i.e. by calling read/write methods. This is shown in Figure 9 below.

![](images/ofs-uvm_ral_structure.png)

**Figure 9 RAL UVM Testbench**

The RAL register models for different CSR's mimics the design registers. All RAL files are located here.

        ofs-f2000x-pl/verification/testbench/ral

The RAL model is generated through the Synopsys RALGEN tool and is used for CSR verification.

### **7.2 RAL Integration**

For UVM RAL model integration to the environment, adapters for each CSR is implemented and integrated into the Testbench Environment. It is used to convert the PCIe bus sequence items into uvm_reg_bus_op and vice versa. The CSR test cases pick up all the registers from the respective CSR blocks and perform a default value, wr/rd check on them. 

### **7.3 RAL Model Generation**

                   
Steps for RAL model generation

Excel(xls) file containing the registers is required. Make sure there are separate xls files for each CSR and the worksheet name must contain the name "reg_fields".  

Excel sheet snapshot example below for EMIF_CSR.xls located at /ipss/mem/rtl/adp

![](images/ofs-uvm_ral_spreadsheet.png)

    • Navigate to ofs-f2000x-pl/ofs-common/verification/common/scripts/ral
    • Copy the excel file (xls) to the above area
    • In the bash terminal run mk_ral.sh <Excel sheet name without extension > <output *.sv file name without ral_  prepended >
    • The above steps generate two ral *.sv files. File with _cov suffix is a coverage enabled ral model. 
    • Copy *.sv files to ofs-f2000x-pl/verification/testbench/ral

![](images/ofs-uvm_ral_flow.png)

    • As an example to generate ral_ac_ce.sv from AC_CE_CSR.xls file the command is 
    
        mk_ral.sh AC_CE_CSR ac_ce 

This generates two ral models (ral_ac_ce.sv and ral_ac_ce_cov.sv)

To add new registers

    • To create new registers, copy existing ones and modify the cells in the xls. Make sure the last line is also a copied blank line
    • Follow all the steps of RAL model generation

To Generate a RAL model when a new xls sheet is created for a new component

    • Copy the relevant xls sheet to ofs-f2000x-pl/ofs-common/verification/common/scripts/ral
    • Follow all the steps of RAL model generation


### **7.4 Top Level Verification Architecture for CSR testing**


### **7.4.1 Testbench components**


The testbench components for RAL are defined below

    • ral_reg_iofs_* (uvm_reg) generated by the steps as mentioned in section 5.3 

The uvm register class is written by extending the uvm_reg. A register represents a set of fields that are accessible as a single entity Each register contains any number of fields, which mirror the values of the corresponding elements in hardware

    • ral_block_iofs_* (uvm_block) generated in the same register file

A register model is an instance of a register block, which may contain any number of registers, register files, memories, and other blocks

    • ral_block_ofs (uvm_block) – Contains all the CSR block instantiations
    • Reg2vip_*_adapter (uvm_reg_adapter) – This class defines an interface for converting between uvm_reg_bus_op and a specific bus transaction. For each CSR a respective adapter is present

All the components are defined in ofs-f2000x-pl/ofs-common/verification/testbench

Integration of components in testbench

    • The RAL blocks and adapters for each CSR is instantiated in tb_env
    • The bar range for each CSR is also set in the tb_env

Sample Environment Integration snippets 

![](images/ofs-uvm_ral_snippet1.png)

![](images/ofs-uvm_ral_snippet2.png)

![](images/ofs-uvm_ral_snippet3.png)

![](images/ofs-uvm_ral_snippet4.png)

<br><br>


## **8 Modifying UVM Testbench**


The next sections describe what needs to be considered when modifying the UVM, adding a new interface to the testbench and creating a new UVM test for a customised OFS Accelerator platform.

## **8.1 Modifying UVM environment for new Shell Variant**


OFS f2000x comprises a shell based on PCIe Gen4x16 and is named base_x16

This base_x16 shell is described by an RTL file list, IP File lists and setup scripts to complete the build flow

## **8.2 Modifying UVM environment and setting up Compile and Run flow**


All the variants can mostly reuse the existing UVM infrastructure to setup the build and run flow

    • Create directory under $OFS_BUILD_ROOT new variant e.g ofs-n9000
    • Change directory to $OFS_BUILD_ROOT/ofs-n9000/verification/scripts
    • modify Makefile it to point to the new RTL, IP and script files. 

Following these three steps above will enable the build and sim flow to run the existing UVM TB and tests with new IOFS n9000 variant.

Adding a new interface requires signal connections in the testbench. An additional BFM or verification IP is needed to drive the new interface. The main testbench file tb_top.sv is found at the following location

        ofs-f2000x-pl/verification/testbench

## **8.3 Adding a new RAL directory**


In case the design has many register changes and the user decides to generate all the new RAL models instead of reusing from existing base RAL models, the following steps will help to create and integrate a new RALDIR in the UVM environment.

    • Generate the new RAL files in desired directory. Preferably under the "ofs-f2000x-pl/verification/common/testbench" 
    • By default, the Makefile points to base FIM RAL so set the RALDIR path in the Makefile to the new generated RAL file directory

## **8.4 Modifying TB/Test files for new Variant**


Create a define for the new variant. e.g 'define FIM_NEW. If you are modifying common files then add new logic under this define so other projects will not get affected with variant specific change.

If there are more changes, please create separate "testbench" and "test" folders under this new variant. 

    • Extend variant specific env file from base env file to add variant specific changes.
    • Create new test/seq lib files in "tests" folder.
    • Create new variant package, add new TB/Tests/Sequence lib files and also import the base package files.

If you are adding new files then make sure it's included in Makefile for the build+run flow. 

## **8.5 UVM PCIe Drivers**


The "svt_pcie_driver_app_transaction_base_sequence" is part of Synopsys PCIe VIP library. You can find the sequence definition in the following two directories

    • Navigate to "$DESIGNWARE_HOME/vip/svt/pcie_svt/Q-2020.03/sverilog/src/vcs/svt_pcie_driver_app_transaction_sequence_collection.svp" file. All the base and PCIe sequences are defined in this file.
    
    • When the OFS UVM build command is executed, it creates "vip" directory under "$OFS_BUILD_ROOT/ofs-f2000x-pl/verification". You can also find the same sequence file at "$IOFS_BUILD_ROOT/ofs-f2000x/verification/vip/pcie_vip/src/sverilog/vcs/svt_pcie_driver_app_transaction_sequence_collection.sv"

## Notices & Disclaimers

Altera® Corporation technologies may require enabled hardware, software or service activation. No product or component can be absolutely secure. Performance varies by use, configuration and other factors. Your costs and results may vary. You may not use or facilitate the use of this document in connection with any infringement or other legal analysis concerning Altera or Intel products described herein. You agree to grant Altera Corporation a non-exclusive, royalty-free license to any patent claim thereafter drafted which includes subject matter disclosed herein. No license (express or implied, by estoppel or otherwise) to any intellectual property rights is granted by this document, with the sole exception that you may publish an unmodified copy. You may create software implementations based on this document and in compliance with the foregoing that are intended to execute on the Altera or Intel product(s) referenced in this document. No rights are granted to create modifications or derivatives of this document. The products described may contain design defects or errors known as errata which may cause the product to deviate from published specifications. Current characterized errata are available on request. Altera disclaims all express and implied warranties, including without limitation, the implied warranties of merchantability, fitness for a particular purpose, and non-infringement, as well as any warranty arising from course of performance, course of dealing, or usage in trade. You are responsible for safety of the overall system, including compliance with applicable safety-related requirements or standards. © Altera Corporation. Altera, the Altera logo, and other Altera marks are trademarks of Altera Corporation. Other names and brands may be claimed as the property of others.

OpenCL* and the OpenCL* logo are trademarks of Apple Inc. used by permission of the Khronos Group™.  
[OFS f2000x FIM Github Branch]: https://github.com/OFS/ofs-f2000x-pl
[OFS FIM_COMMON Github Branch]: https://github.com/OFS/ofs-fim-common
[OPAE SDK Repo]: https://github.com/OFS/opae-sdk/
[opae-sim]: https://github.com/OFS/opae-sim
[OPAE SDK Branch]: https://github.com/OFS/opae-sdk/tree/2.10.0-1
[OPAE SDK Tag]: https://github.com/OFS/opae-sdk/releases/tag/2.10.0-1
[OPAE SDK SIM Branch]: https://github.com/OFS/opae-sim/tree/2.10.0-1
[OPAE SDK SIM Tag]: https://github.com/OFS/opae-sim/releases/tag/2.10.0-1
[Linux DFL]: https://github.com/OFS/linux-dfl
[Kernel Driver Branch]: https://github.com/OFS/linux-dfl/tree/ofs-2023.1-5.15-1
[Kernel Driver Tag]: https://github.com/OFS/linux-dfl/releases/tag/ofs-2023.1-5.15-1
[OFS Release]: https://github.com/OFS/ofs-f2000x-pl/releases/
[ofs-platform-afu-bbb]: https://github.com/OFS/ofs-platform-afu-bbb

[intel-fpga-bbb]: https://github.com/OPAE/intel-fpga-bbb.git
[examples AFU]: https://github.com/OFS/examples-afu.git
[Quartus® Prime Pro Edition Linux]: https://www.altera.com/downloads
[evaluation script]: https://github.com/OFS/ofs-f2000x-pl/tree/release/ofs-2024.1-1
[release notes]: ${{env.F2000X_OFS_FIM_RELEASE_PAGE_URL}}

[OFS]: https://github.com/OFS
[OFS GitHub page]: https://ofs.github.io
[DFL Wiki]: https://github.com/OPAE/linux-dfl/wiki
[FPGA Device Feature List Framework Overview]: https://github.com/OFS/linux-dfl/blob/fpga-ofs-dev/Documentation/fpga/dfl.rst
[FME_CSR.xls]: https://github.com/OFS/ofs-fim-common/blob/release/ofs-2023.1/src/common/fme/xls/osc/FME_CSR.xls
[fme_csr.sv]: https://github.com/OFS/ofs-fim-common/blob/release/ofs-2023.1/src/common/fme/fme_csr.sv

[Ethernet Subsystem Intel FPGA IP User Guide]: https://docs.altera.com/r/docs/773413/25.3/ethernet-subsystem-ip-user-guide/introduction
[Intel FPGA IP Subsystem for PCI Express IP User Guide]: https://github.com/OFS/ofs.github.io/blob/main/docs/hw/common/user_guides/ug_qs_pcie_ss.pdf
[Memory Subsystem Intel FPGA IP User Guide]: https://docs.altera.com/r/docs/789389/23.4-1.0.1/intel-agilextm-7-f-series-and-i-series-fpga-memory-subsystem-ip-user-guide/download-document

[FPGA Device Feature List (DFL) Framework Overview]: https://github.com/OPAE/linux-dfl/blob/fpga-ofs-dev/Documentation/fpga/dfl.rst#fpga-device-feature-list-dfl-framework-overview
[BMC User Guide: Section 15 Single Event Upset Reporting]: https://github.com/otcshare/intel-ofs-docs/blob/main/f2000x/user_guides/ug_bmc_ofs_f2000x/ug_dev_bmc_ofs_f2000x.md#150-single-event-upset-reporting
[Agilex 7 SEU Mitigation User Guide]: https://docs.altera.com/r/docs/683128/25.3/agilextm-7-seu-mitigation-user-guide/agilextm-7-seu-mitigation-overview
[Operating System Support]: https://www.intel.com/content/www/us/en/support/programmable/support-resources/design-software/os-support.html

[Open FPGA Stack Reference Manual - MMIO Regions section]: ../../reference_manuals/ofs_fim/mnl_fim_ofs.md#6-mmio-regions
[Device Feature Header (DFH) structure]: ../../reference_manuals/ofs_fim/mnl_fim_ofs.md#611-device-feature-header-dfh-structure

[Token authentication requirements for Git operations]: https://github.blog/2020-12-15-token-authentication-requirements-for-git-operations/
[Creating a personal access token]: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token#creating-a-personal-access-token-classic

[Analyzing and Optimizing the Design Floorplan]: https://www.intel.com/content/www/us/en/docs/programmable/683641/23-1/analyzing-and-optimizing-the-design-03170.html
[Partial Reconfiguration Design Flow - Step 3: Floorplan the Design]: https://www.intel.com/content/www/us/en/docs/programmable/683834/23-1/step-3-floorplan-the-design.html
[PCI-SIG]: http://www.pcisig.com
[Quartus Prime Pro Edition User Guide: Debug Tools]: https://docs.altera.com/r/docs/683819/26.1/quartus-prime-pro-edition-user-guide/answers-to-top-faqs
[Altera Download Cable II]: https://docs.altera.com/r/docs/683719/current/intel-fpga-download-cable-ii-user-guide/setting-up-the-intel-fpga-download-cable-ii
[Altera Download Cable (formerly USB-Blaster) Driver for Linux]: https://docs.altera.com/r/docs/683719/current/intel-fpga-download-cable-ii-user-guide/installing-the-intel-fpga-download-cable-ii-driver-on-linux-systems

[Compiling the FIM in preparation for designing your AFU]: #6-compiling-the-fim-in-preparation-for-designing-your-afu

[Connecting an AFU to a Platform using PIM]: https://github.com/OPAE/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_AFU_interface.md
[PIM Core Concepts]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_core_concepts.md
[AFU Tutorial]: https://github.com/OFS/examples-afu/tree/main/tutorial
[AFU types]: https://github.com/OFS/examples-afu/tree/main/tutorial/afu_types
[Host Channel]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_ifc_host_channel.md
[Local Memory]: https://github.com/OFS/ofs-platform-afu-bbb/blob/master/plat_if_develop/ofs_plat_if/docs/PIM_ifc_local_mem.md
[OPAE C API]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/sw/fpga_api/prog_guide/readme/#opae-c-api-programming-guide
[Signal Tap Logic Analyzer: Introduction & Getting Started]: https://docs.altera.com/r/docs/683819/26.1/quartus-prime-pro-edition-user-guide/signal-tap-logic-analyzer-introduction
[Quartus Pro Prime Download]: https://www.altera.com/downloads

[6.2 Installing the OPAE SDK On the Host]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/user_guides/ug_qs_ofs_f2000x/ug_qs_ofs_f2000x/#62-installing-the-opae-sdk-on-the-host

[PIM Tutorial]: https://github.com/OFS/examples-afu/tree/main/tutorial
[Non-PIM AFU Development]: https://github.com/OFS/examples-afu/tree/main/tutorial

[FIM Technical Reference Manual: Interconnect Fabric]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/reference_manuals/ofs_fim/mnl_fim_ofs/#5-interconnect-fabric

[PCI Express Subsystem IP User Guide]: https://docs.altera.com/r/docs/789389/23.4-1.0.1/intel-agilextm-7-f-series-and-i-series-fpga-memory-subsystem-ip-user-guide/download-document

[Altera Memory Subsystem IP User Guide]: https://github.com/OFS/ofs.github.io/blob/main/docs/hw/common/user_guides/ug_qs_pcie_ss.pdf

[Altera Ethernet Subsystem IP User Guide]: https://docs.altera.com/r/docs/773413/25.3/ethernet-subsystem-ip-user-guide/introduction

[Pin-Out Files for Altera FPGAs]: https://www.altera.com/developers/device-resources/pinouts

[Clone the OFS Git Repo]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#421-clone-the-ofs-git-repo
[Setting Up Required Environment Variables]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#441-setting-up-required-environment-variables
[How to Resize the Partial Reconfiguration Region]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#54-how-to-resize-the-partial-reconfiguration-region
[Compiling the FIM]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#442-compiling-the-fim
[High Level Development Flow]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#4-high-level-development-flow
[Custom FIM Development Flow]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#5-custom-fim-development-flow
[Create a Relocatable PR Directory Tree]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#443-create-a-relocatable-pr-directory-tree-from-the-base_x16-fim
[Pre-Requisites for Adding Hello FIM]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#515-pre-requisites-for-adding-hello-fim
[How to add a new module to the FIM]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#51-how-to-add-a-new-module-to-the-fim
[Installation of OFS]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#42-installation-of-ofs
[How to compile the FIM in preparation for designing your AFU]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#53-how-to-compile-the-fim-in-preparation-for-designing-your-afu
[Compiling the OFS FIM Using Quartus GUI]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#444-compiling-the-ofs-fim-using-quartus-gui

[Configuring the FPGA with a SOF Image via JTAG]: https://ofs.github.io/${{env.OFS_mkdocs_release}}/hw/f2000x/dev_guides/fim_dev/ug_dev_fim_ofs/#522-configuring-the-fpga-with-a-sof-image-via-jtag

[OFS-F2000X-PL release]: https://github.com/OFS/ofs-f2000x-pl/releases/ofs-2024.1-1

[E-Tile Channel Placement Tool]: https://docs.altera.com/r/docs/683723/current/e-tile-transceiver-phy-user-guide/e-tile-channel-placement-tool

[Pin-Out Files for Intel FPGAs]: https://www.intel.com/content/www/us/en/support/programmable/support-resources/devices/lit-dp.html
 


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

