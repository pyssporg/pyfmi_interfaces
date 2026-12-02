#ifndef DEMO_INTERFACECOMMON_H
#define DEMO_INTERFACECOMMON_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* Generated from interface package Demo. Do not edit manually. */

typedef struct Demo_Signal {
  double value;
} Demo_Signal;

typedef enum Demo_DataType {
  DEMO_DATA_NONE = 0,
  DEMO_DATA_REAL = 1,
  DEMO_DATA_INTEGER = 2,
  DEMO_DATA_BOOLEAN = 3,
  DEMO_DATA_STRING = 4,
} Demo_DataType;

typedef struct Demo_VrMapping {
  void* data;
  Demo_DataType type;
  bool writable;
} Demo_VrMapping;

#endif  /* DEMO_INTERFACECOMMON_H */
