

# Namespace opae::fpga::types::detail



[**Namespace List**](namespaces.md) **>** [**opae**](namespaceopae.md) **>** [**fpga**](namespaceopae_1_1fpga.md) **>** [**types**](namespaceopae_1_1fpga_1_1types.md) **>** [**detail**](namespaceopae_1_1fpga_1_1types_1_1detail.md)






















## Public Types

| Type | Name |
| ---: | :--- |
| typedef bool(\* | [**exception\_fn**](#typedef-exception_fn)  <br>_typedef function pointer that returns bool if result is FPGA\_OK_  |






## Public Static Attributes

| Type | Name |
| ---: | :--- |
|  [**exception\_fn**](namespaceopae_1_1fpga_1_1types_1_1detail.md#typedef-exception_fn) | [**opae\_exceptions**](#variable-opae_exceptions)   = `/* multi line expression */`<br> |














## Public Functions

| Type | Name |
| ---: | :--- |
|  constexpr bool | [**is\_ok**](#function-is_ok) ([**fpga\_result**](types__enum_8h.md#enum-fpga_result) result, const [**opae::fpga::types::src\_location**](classopae_1_1fpga_1_1types_1_1src__location.md) & loc) <br>_is\_ok is a template function that throws an excpetion of its template argument type if the result code is not FPGA\_OK._  |


## Public Static Functions

| Type | Name |
| ---: | :--- |
|  void | [**assert\_fpga\_ok**](#function-assert_fpga_ok) ([**fpga\_result**](types__enum_8h.md#enum-fpga_result) result, const [**opae::fpga::types::src\_location**](classopae_1_1fpga_1_1types_1_1src__location.md) & loc) <br> |


























## Public Types Documentation




### typedef exception\_fn 

_typedef function pointer that returns bool if result is FPGA\_OK_ 
```C++
typedef bool(* opae::fpga::types::detail::exception_fn) (fpga_result, const opae::fpga::types::src_location &loc);
```




<hr>
## Public Static Attributes Documentation




### variable opae\_exceptions 

```C++
exception_fn opae::fpga::types::detail::opae_exceptions[12];
```




<hr>
## Public Functions Documentation




### function is\_ok 

_is\_ok is a template function that throws an excpetion of its template argument type if the result code is not FPGA\_OK._ 
```C++
template<typename T>
constexpr bool opae::fpga::types::detail::is_ok (
    fpga_result result,
    const opae::fpga::types::src_location & loc
) 
```



Otherwise it returns true. 


        

<hr>
## Public Static Functions Documentation




### function assert\_fpga\_ok 

```C++
static inline void opae::fpga::types::detail::assert_fpga_ok (
    fpga_result result,
    const opae::fpga::types::src_location & loc
) 
```




<hr>

------------------------------
The documentation for this class was generated from the following file `docs/sw/include/opae/cxx/core/except.h`

