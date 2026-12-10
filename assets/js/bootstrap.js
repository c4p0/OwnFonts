// bootstrap js components
// import Alert from "js/bootstrap/src/alert";
// import Button from "js/bootstrap/src/button";
// import Carousel from "js/bootstrap/src/carousel";
import Collapse from "js/bootstrap/src/collapse";
import Dropdown from "js/bootstrap/src/dropdown";
import Modal from "js/bootstrap/src/modal";

// El paquete no crea el global: lo usan los scripts de la página (modales del editor y de la cuenta)
window.bootstrap = { Collapse, Dropdown, Modal };
// import Offcanvas from "js/bootstrap/src/offcanvas";
// import Popover from "js/bootstrap/src/popover";
// import ScrollSpy from "js/bootstrap/src/scrollspy";
// import Tab from "js/bootstrap/src/tab";
// import Toast from "js/bootstrap/src/toast";
// import Tooltip from "js/bootstrap/src/tooltip";

// bootstrap popover and toats
// (function () {
//   "use strict";
//   let toastElList = [].slice.call(document.querySelectorAll(".toast"));
//   let toastList = toastElList.map(function (toastEl) {
//     return new Toast(toastEl);
//   });

//   toastList.forEach(function (toast) {
//     toast.show();
//   });

//   let popoverTriggerList = [].slice.call(
//     document.querySelectorAll('[data-bs-toggle="popover"]')
//   );
//   popoverTriggerList.map(function (popoverTriggerEl) {
//     return new Popover(popoverTriggerEl);
//   });
// })();
