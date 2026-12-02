#ifndef DEMO_SCALE_HOOKS_H
#define DEMO_SCALE_HOOKS_H

#include "Demo_Scale.h"
#include "fmi2/fmi2Functions.h"

/* Model hooks for Demo.Scale. Implemented in Demo_Scale_model.cpp. */

#ifdef __cplusplus
struct Demo_Scale_RuntimeContext {
  const fmi2CallbackFunctions* callbacks;
  const char* instance_name;
  const bool* value_set;  /* length Demo_Scale_VrCount; true = set since the last DoStep */
};

static inline Demo_Scale_RuntimeContext* Demo_Scale_context(
    Demo_Scale_Instance* instance) {
  return static_cast<Demo_Scale_RuntimeContext*>(instance->runtime_context);
}
#endif

#ifdef __cplusplus
extern "C" {
#endif

fmi2Status Demo_Scale_model_initialize(Demo_Scale_Instance* instance);

fmi2Status Demo_Scale_model_do_step(
    Demo_Scale_Instance* instance, fmi2Real current_communication_point,
    fmi2Real communication_step_size);

fmi2Status Demo_Scale_model_terminate(Demo_Scale_Instance* instance);

/* Called before fmi2Reset clears the instance. The returned status is
   propagated; the user_data pointer survives the reset. */
fmi2Status Demo_Scale_model_reset(Demo_Scale_Instance* instance);

/* Called from fmi2FreeInstance, before the instance is deleted. The
   status is ignored: the FMI interface cannot report a free failure. */
fmi2Status Demo_Scale_model_free(Demo_Scale_Instance* instance);

#ifdef __cplusplus
}
#endif

#endif  /* DEMO_SCALE_HOOKS_H */
