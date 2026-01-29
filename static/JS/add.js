let dropdown = document.getElementById("type");
let hsn = document.getElementsByClassName("hsn");
let imi = document.getElementsByClassName("imi");
let variant = document.getElementsByClassName("variant");
let desc = document.getElementsByClassName("desc");
let manu = document.getElementsByClassName("manu");
let exp = document.getElementsByClassName("exp");
let warranty = document.getElementsByClassName("warranty");
let cp = document.getElementsByClassName("cp");
let profit = document.getElementsByClassName("profit");
let stock = document.getElementsByClassName("stock");
let tax = document.getElementsByClassName("tax");
let tax_field = document.getElementById("tax_field");
tax_field.value = 13;

imi[0].style.display = "none";
exp[0].style.display = "none";
variant[0].style.display = "none";
warranty[0].style.display = "none";

var dropdown_value = dropdown[0].value;

dropdown.addEventListener("change", function () {
  dropdown_value = dropdown.value;

  imi[0].style.display = "none";
  exp[0].style.display = "none";
  variant[0].style.display = "none";
  warranty[0].style.display = "none";

  if (dropdown_value == "food") {
    exp[0].style.display = "";
    tax_field.value = 9;
  }

  if (dropdown_value == "phone") {
    imi[0].style.display = "";
    variant[0].style.display = "";
    warranty[0].style.display = "";
    tax_field.value = 18;
  }

  if (dropdown_value == "electronics") {
    warranty[0].style.display = "";
    tax_field.value = 19;
  }
});
