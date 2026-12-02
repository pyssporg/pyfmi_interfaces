#ifndef DEMO_SCALE_H
#define DEMO_SCALE_H

#include "Demo_InterfaceCommon.h"

/* Generated interface for Demo.Scale. Do not edit manually. */

#define DEMO_SCALE_GUID "{1cd5dff9-41fe-5fdf-abd6-fe39bc507661}"

typedef enum Demo_Scale_ValueReference {
  DEMO_SCALE_VR_GAIN = 0,
  DEMO_SCALE_VR_U_VALUE = 1,
  DEMO_SCALE_VR_Y_VALUE = 2,
} Demo_Scale_ValueReference;

enum { Demo_Scale_VrCount = 3 };

#ifdef __cplusplus
#include <string>

struct Demo_Scale_Instance {
  Demo_VrMapping vr_map[3] = {};
  double gain = 2.0;
  Demo_Signal u = {};
  Demo_Signal y = {};
  /* Implementer-owned state; the runtime never reads or writes it. */
  void* user_data = nullptr;
  void* runtime_context = nullptr;  /* Shell-owned; the runtime sets it, the model reads it. */
};

inline void Demo_Scale_initialize_vr_map(Demo_Scale_Instance* instance) {
  for (size_t i = 0; i < Demo_Scale_VrCount; ++i) {
    instance->vr_map[i] = {nullptr, DEMO_DATA_NONE, false};
  }
  instance->vr_map[DEMO_SCALE_VR_GAIN] = {&instance->gain, DEMO_DATA_REAL, true};
  instance->vr_map[DEMO_SCALE_VR_U_VALUE] = {&instance->u.value, DEMO_DATA_REAL, true};
  instance->vr_map[DEMO_SCALE_VR_Y_VALUE] = {&instance->y.value, DEMO_DATA_REAL, false};
}

#endif  /* __cplusplus */
#endif  /* DEMO_SCALE_H */