package Demo {
  port def Signal {
    attribute value : Real;
  }

  part def Offset {
    attribute bias : Real = 1.0;
    in port u : Signal;
    out port y : Signal;
  }

  part def Scale {
    attribute gain : Real = 2.0;
    in port u : Signal;
    out port y : Signal;
  }

  part def Root {
    part Offset : Offset;
    part Scale : Scale;
  }
}
