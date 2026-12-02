#ifndef DEMO_OFFSET_HOOKS_H
#define DEMO_OFFSET_HOOKS_H

#include "Demo_Offset.h"
#include "fmi2/fmi2Functions.h"

/* Model hooks for Demo.Offset. Implemented in Demo_Offset_model.cpp. */

#ifdef __cplusplus
struct Demo_Offset_RuntimeContext {
  const fmi2CallbackFunctions* callbacks;
  const char* instance_name;
  const bool* value_set;  /* length Demo_Offset_VrCount; true = set since the last DoStep */
};

static inline Demo_Offset_RuntimeContext* Demo_Offset_context(
    Demo_Offset_Instance* instance) {
  return static_cast<Demo_Offset_RuntimeContext*>(instance->runtime_context);
}
#endif

#ifdef __cplusplus
extern "C" {
#endif

fmi2Status Demo_Offset_model_initialize(Demo_Offset_Instance* instance);

fmi2Status Demo_Offset_model_do_step(
    Demo_Offset_Instance* instance, fmi2Real current_communication_point,
    fmi2Real communication_step_size);

fmi2Status Demo_Offset_model_terminate(Demo_Offset_Instance* instance);

/* Called before fmi2Reset clears the instance. The returned status is
   propagated; the user_data pointer survives the reset. */
fmi2Status Demo_Offset_model_reset(Demo_Offset_Instance* instance);

/* Called from fmi2FreeInstance, before the instance is deleted. The
   status is ignored: the FMI interface cannot report a free failure. */
fmi2Status Demo_Offset_model_free(Demo_Offset_Instance* instance);

#ifdef __cplusplus
}
#endif

#endif  /* DEMO_OFFSET_HOOKS_H */
