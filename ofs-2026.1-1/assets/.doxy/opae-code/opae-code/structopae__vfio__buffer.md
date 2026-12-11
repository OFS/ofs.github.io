

# Struct opae\_vfio\_buffer



[**ClassList**](annotated.md) **>** [**opae\_vfio\_buffer**](structopae__vfio__buffer.md)



_System DMA buffer._ [More...](#detailed-description)

* `#include <vfio.h>`





















## Public Attributes

| Type | Name |
| ---: | :--- |
|  uint64\_t | [**buffer\_iova**](#variable-buffer_iova)  <br>_Buffer IOVA address._  |
|  uint8\_t \* | [**buffer\_ptr**](#variable-buffer_ptr)  <br>_Buffer virtual address._  |
|  size\_t | [**buffer\_size**](#variable-buffer_size)  <br>_Buffer size._  |
|  int | [**flags**](#variable-flags)  <br>_See opae\_vfio\_buffer\_flags._  |












































## Detailed Description


Describes a system memory address space that is capable of DMA. 


    
## Public Attributes Documentation




### variable buffer\_iova 

_Buffer IOVA address._ 
```C++
uint64_t opae_vfio_buffer::buffer_iova;
```




<hr>



### variable buffer\_ptr 

_Buffer virtual address._ 
```C++
uint8_t* opae_vfio_buffer::buffer_ptr;
```




<hr>



### variable buffer\_size 

_Buffer size._ 
```C++
size_t opae_vfio_buffer::buffer_size;
```




<hr>



### variable flags 

_See opae\_vfio\_buffer\_flags._ 
```C++
int opae_vfio_buffer::flags;
```




<hr>

------------------------------
The documentation for this class was generated from the following file `docs/sw/include/opae/vfio.h`

