/* Model behaviour for Demo.Offset.
   The generator creates this file once and never rewrites it. */
#include "Demo_Offset_hooks.h"

fmi2Status Demo_Offset_model_initialize(Demo_Offset_Instance* instance) {
  (void)instance;
  /* TODO: initialise derived model state from its parameters and inputs.
     Parameters already hold their start values; a no-op is valid. */
  return fmi2OK;
}

fmi2Status Demo_Offset_model_do_step(
    Demo_Offset_Instance* instance, fmi2Real current_communication_point,
    fmi2Real communication_step_size) {
  (void)instance;
  (void)current_communication_point;
  (void)communication_step_size;
  /* TODO: advance the model by communication_step_size. */
  return fmi2Error;
}

fmi2Status Demo_Offset_model_terminate(Demo_Offset_Instance* instance) {
  (void)instance;
  return fmi2OK;
}

fmi2Status Demo_Offset_model_reset(Demo_Offset_Instance* instance) {
  (void)instance;
  /* TODO: release anything that must not survive a reset.
     user_data itself survives; the runtime restores it. */
  return fmi2OK;
}

fmi2Status Demo_Offset_model_free(Demo_Offset_Instance* instance) {
  (void)instance;
  /* TODO: release user_data and any resource it owns. */
  return fmi2OK;
}
