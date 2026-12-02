import Swal from 'sweetalert2'

const Toast = Swal.mixin({
  toast: true,
  position: 'top',
  showConfirmButton: false,
  timer: 2500,
  timerProgressBar: true,
})

// A short pop-up confirming something worked. Errors stay on the page, next to what caused them.
export const notify = (title, icon = 'success') => Toast.fire({ icon, title })
