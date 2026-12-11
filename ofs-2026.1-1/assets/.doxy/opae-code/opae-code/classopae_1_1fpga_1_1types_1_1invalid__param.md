

# Class opae::fpga::types::invalid\_param



[**ClassList**](annotated.md) **>** [**opae**](namespaceopae.md) **>** [**fpga**](namespaceopae_1_1fpga.md) **>** [**types**](namespaceopae_1_1fpga_1_1types.md) **>** [**invalid\_param**](classopae_1_1fpga_1_1types_1_1invalid__param.md)



[_**invalid\_param**_](classopae_1_1fpga_1_1types_1_1invalid__param.md) _exception_[More...](#detailed-description)

* `#include <except.h>`



Inherits the following classes: [opae::fpga::types::except](classopae_1_1fpga_1_1types_1_1except.md)




























## Public Static Attributes inherited from opae::fpga::types::except

See [opae::fpga::types::except](classopae_1_1fpga_1_1types_1_1except.md)

| Type | Name |
| ---: | :--- |
|  const std::size\_t | [**MAX\_EXCEPT**](classopae_1_1fpga_1_1types_1_1except.md#variable-max_except)   = `256`<br> |


























## Public Functions

| Type | Name |
| ---: | :--- |
|   | [**invalid\_param**](#function-invalid_param) ([**src\_location**](classopae_1_1fpga_1_1types_1_1src__location.md) loc) noexcept<br>[_**invalid\_param**_](classopae_1_1fpga_1_1types_1_1invalid__param.md) _constructor_ |


## Public Functions inherited from opae::fpga::types::except

See [opae::fpga::types::except](classopae_1_1fpga_1_1types_1_1except.md)

| Type | Name |
| ---: | :--- |
|   | [**except**](classopae_1_1fpga_1_1types_1_1except.md#function-except-13) ([**src\_location**](classopae_1_1fpga_1_1types_1_1src__location.md) loc) noexcept<br>_except constructor The fpga\_result value is FPGA\_EXCEPTION._  |
|   | [**except**](classopae_1_1fpga_1_1types_1_1except.md#function-except-23) ([**fpga\_result**](types__enum_8h.md#enum-fpga_result) res, [**src\_location**](classopae_1_1fpga_1_1types_1_1src__location.md) loc) noexcept<br>_except constructor_  |
|   | [**except**](classopae_1_1fpga_1_1types_1_1except.md#function-except-33) ([**fpga\_result**](types__enum_8h.md#enum-fpga_result) res, const char \* msg, [**src\_location**](classopae_1_1fpga_1_1types_1_1src__location.md) loc) noexcept<br>_except constructor_  |
|   | [**operator fpga\_result**](classopae_1_1fpga_1_1types_1_1except.md#function-operator-fpga_result) () noexcept const<br>_Convert this except to its fpga\_result._  |
| virtual const char \* | [**what**](classopae_1_1fpga_1_1types_1_1except.md#function-what) () noexcept override const<br>_Convert this except to an informative string._  |
















## Protected Attributes inherited from opae::fpga::types::except

See [opae::fpga::types::except](classopae_1_1fpga_1_1types_1_1except.md)

| Type | Name |
| ---: | :--- |
|  char | [**buf\_**](classopae_1_1fpga_1_1types_1_1except.md#variable-buf_)  <br> |
|  [**src\_location**](classopae_1_1fpga_1_1types_1_1src__location.md) | [**loc\_**](classopae_1_1fpga_1_1types_1_1except.md#variable-loc_)  <br> |
|  const char \* | [**msg\_**](classopae_1_1fpga_1_1types_1_1except.md#variable-msg_)  <br> |
|  [**fpga\_result**](types__enum_8h.md#enum-fpga_result) | [**res\_**](classopae_1_1fpga_1_1types_1_1except.md#variable-res_)  <br> |






































## Detailed Description


[**invalid\_param**](classopae_1_1fpga_1_1types_1_1invalid__param.md) tracks the source line of origin for exceptions thrown when the error code FPGA\_INVALID\_PARAM is returned from a call to an OPAE C API function 


    
## Public Functions Documentation




### function invalid\_param 

[_**invalid\_param**_](classopae_1_1fpga_1_1types_1_1invalid__param.md) _constructor_
```C++
inline opae::fpga::types::invalid_param::invalid_param (
    src_location loc
) noexcept
```





**Parameters:**


* `loc` Location where the exception was constructed. 




        

<hr>

------------------------------
The documentation for this class was generated from the following file `docs/sw/include/opae/cxx/core/except.h`

