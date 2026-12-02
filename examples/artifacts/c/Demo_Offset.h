#ifndef DEMO_OFFSET_H
#define DEMO_OFFSET_H

#include "Demo_InterfaceCommon.h"

/* Generated interface for Demo.Offset. Do not edit manually. */

#define DEMO_OFFSET_GUID "{d98ec1b0-dca6-5ac2-8ce2-e7802b4d545a}"

typedef enum Demo_Offset_ValueReference {
  DEMO_OFFSET_VR_BIAS = 0,
  DEMO_OFFSET_VR_U_VALUE = 1,
  DEMO_OFFSET_VR_Y_VALUE = 2,
} Demo_Offset_ValueReference;

enum { Demo_Offset_VrCount = 3 };

typedef struct Demo_Offset_VrInfo {
  unsigned int value_reference;
  Demo_DataType type;
  bool writable;
} Demo_Offset_VrInfo;

static const Demo_Offset_VrInfo Demo_Offset_VR_INFO[] = {
  {DEMO_OFFSET_VR_BIAS, DEMO_DATA_REAL, true},
  {DEMO_OFFSET_VR_U_VALUE, DEMO_DATA_REAL, true},
  {DEMO_OFFSET_VR_Y_VALUE, DEMO_DATA_REAL, false},
};
enum { Demo_Offset_VrInfoCount = 3 };

#ifdef __cplusplus
#include <string>

struct Demo_Offset_Instance {
  Demo_VrMapping vr_map[3] = {};
  double bias = 1.0;
  Demo_Signal u = {};
  Demo_Signal y = {};
  /* Implementer-owned state; the runtime never reads or writes it. */
  void* user_data = nullptr;
  void* runtime_context = nullptr;  /* Shell-owned; the runtime sets it, the model reads it. */
};

inline void Demo_Offset_initialize_vr_map(Demo_Offset_Instance* instance) {
  for (size_t i = 0; i < Demo_Offset_VrCount; ++i) {
    instance->vr_map[i] = {nullptr, DEMO_DATA_NONE, false};
  }
  instance->vr_map[DEMO_OFFSET_VR_BIAS] = {&instance->bias, DEMO_DATA_REAL, true};
  instance->vr_map[DEMO_OFFSET_VR_U_VALUE] = {&instance->u.value, DEMO_DATA_REAL, true};
  instance->vr_map[DEMO_OFFSET_VR_Y_VALUE] = {&instance->y.value, DEMO_DATA_REAL, false};
}

#endif  /* __cplusplus */
#endif  /* DEMO_OFFSET_H */