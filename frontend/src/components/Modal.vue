<template>
  <div class="modal fade" ref="modalRef" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">{{ title }}</h5>
          <button
            type="button"
            class="btn-close"
            aria-label="Cerrar"
            @click="close"
          />
        </div>
        <div class="modal-body"><slot /></div>
        <div class="modal-footer">
          <slot name="footer">
            <button
              type="button"
              class="btn btn-outline-secondary"
              @click="close"
            >
              Cerrar
            </button>
          </slot>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { Modal } from "bootstrap";
import { onMounted, ref } from "vue";

const props = defineProps({ title: { type: String, default: "" } });
const emit = defineEmits(["closed"]);
const modalRef = ref(null);
let modalInstance = null;

onMounted(() => {
  modalInstance = new Modal(modalRef.value);
  modalRef.value.addEventListener("hidden.bs.modal", () => emit("closed"));
});

defineExpose({
  open: () => modalInstance.show(),
  close: () => modalInstance.hide(),
});
</script>

<style scoped>
.modal-content {
  border: none;
  border-radius: var(--r);
  box-shadow: var(--s-lg);
}
.modal-header {
  border-bottom: 1px solid var(--c-border);
  padding: 1rem 1.25rem;
}
.modal-footer {
  border-top: 1px solid var(--c-border);
  padding: 0.875rem 1.25rem;
}
.modal-body {
  padding: 1.25rem;
}
</style>
