# Carte des dépendances

Qui suppose quoi : pour chaque lab, les labs que son en-tête « Prérequis » cite. Lue de gauche à droite, une flèche `A --> B` signifie « faire A avant B ». Générée par `tools/revision.py dependances` à partir des README ; pour corriger une dépendance, corrige la ligne Prérequis du lab concerné.

Usage : avant d'attaquer un lab, remonte ses flèches ; si un prérequis est noté C dans ton [suivi](suivi-progression.md), refais-le d'abord. Un nœud `Tome n` signifie « tout le tome ». Les schémas sont par tome pour rester lisibles ; les prérequis d'un autre tome apparaissent en pointillé.

## Tome 0

```mermaid
graph LR
    0_01["0.01"]
    0_02["0.02"]
    0_03["0.03"]
    0_04["0.04"]
    0_01 --> 0_02
    0_01 --> 0_03
    0_02 --> 0_03
    0_01 --> 0_04
    0_02 --> 0_04
    0_03 --> 0_04
```

## Tome 1 · CCNA

```mermaid
graph LR
    1_01["1.01"]
    1_02["1.02"]
    1_03["1.03"]
    1_04["1.04"]
    1_05["1.05"]
    1_06["1.06"]
    1_07["1.07"]
    1_08["1.08"]
    1_09["1.09"]
    1_10["1.10"]
    1_11["1.11"]
    1_12["1.12"]
    1_13["1.13"]
    1_14["1.14"]
    1_15["1.15"]
    1_16["1.16"]
    1_17["1.17"]
    1_18["1.18"]
    1_19["1.19"]
    1_20["1.20"]
    1_21["1.21"]
    1_22["1.22"]
    1_23["1.23"]
    1_24["1.24"]
    1_25["1.25"]
    1_26["1.26"]
    0_01(["0.01"])
    0_02(["0.02"])
    0_03(["0.03"])
    0_04(["0.04"])
    T0[Tome 0] -.-> 1_01
    1_01 --> 1_02
    1_01 --> 1_03
    1_02 --> 1_03
    1_01 --> 1_04
    1_02 --> 1_04
    1_03 --> 1_04
    T0[Tome 0] -.-> 1_05
    1_05 --> 1_06
    1_02 --> 1_07
    1_06 --> 1_07
    T0[Tome 0] -.-> 1_07
    1_05 --> 1_08
    1_05 --> 1_09
    1_06 --> 1_09
    0_02 -.-> 1_10
    0_04 -.-> 1_10
    1_01 --> 1_11
    1_07 --> 1_11
    1_05 --> 1_12
    1_06 --> 1_12
    1_02 --> 1_13
    1_06 --> 1_13
    0_03 -.-> 1_14
    1_06 --> 1_14
    1_08 --> 1_14
    0_04 -.-> 1_15
    1_07 --> 1_15
    1_10 --> 1_15
    0_04 -.-> 1_16
    1_07 --> 1_16
    1_10 --> 1_16
    1_01 --> 1_17
    1_02 --> 1_17
    1_07 --> 1_17
    1_02 --> 1_18
    1_10 --> 1_18
    0_01 -.-> 1_19
    0_04 -.-> 1_19
    1_08 --> 1_19
    0_04 -.-> 1_20
    1_10 --> 1_20
    1_06 --> 1_21
    1_09 --> 1_21
    1_01 --> 1_22
    1_02 --> 1_22
    1_11 --> 1_22
    1_01 --> 1_23
    1_02 --> 1_23
    1_03 --> 1_23
    1_04 --> 1_23
    1_05 --> 1_23
    1_06 --> 1_23
    1_07 --> 1_23
    1_08 --> 1_23
    1_09 --> 1_23
    1_10 --> 1_23
    1_11 --> 1_23
    1_12 --> 1_23
    1_13 --> 1_23
    1_14 --> 1_23
    1_15 --> 1_23
    1_16 --> 1_23
    1_17 --> 1_23
    1_18 --> 1_23
    1_19 --> 1_23
    1_20 --> 1_23
    1_21 --> 1_23
    1_22 --> 1_23
    T1[Tome 1] -.-> 1_24
    1_01 --> 1_25
    1_02 --> 1_25
    1_03 --> 1_25
    1_04 --> 1_25
    1_05 --> 1_25
    1_06 --> 1_25
    1_07 --> 1_25
    1_08 --> 1_25
    1_09 --> 1_25
    1_10 --> 1_25
    1_11 --> 1_25
    1_12 --> 1_25
    1_13 --> 1_25
    1_14 --> 1_25
    1_15 --> 1_25
    1_16 --> 1_25
    1_17 --> 1_25
    1_18 --> 1_25
    1_19 --> 1_25
    1_20 --> 1_25
    1_21 --> 1_25
    1_22 --> 1_25
    1_23 --> 1_25
    0_03 -.-> 1_26
    1_18 --> 1_26
```

## Tome 2 · CCNP

```mermaid
graph LR
    2_01["2.01"]
    2_02["2.02"]
    2_03["2.03"]
    2_04["2.04"]
    2_05["2.05"]
    2_06["2.06"]
    2_07["2.07"]
    2_08["2.08"]
    2_09["2.09"]
    2_10["2.10"]
    2_11["2.11"]
    2_12["2.12"]
    2_13["2.13"]
    2_14["2.14"]
    2_15["2.15"]
    2_16["2.16"]
    2_17["2.17"]
    2_18["2.18"]
    2_19["2.19"]
    2_20["2.20"]
    2_21["2.21"]
    2_22["2.22"]
    2_23["2.23"]
    2_24["2.24"]
    2_25["2.25"]
    2_26["2.26"]
    2_27["2.27"]
    2_28["2.28"]
    2_29["2.29"]
    2_30["2.30"]
    2_31["2.31"]
    2_32["2.32"]
    2_33["2.33"]
    2_34["2.34"]
    2_35["2.35"]
    2_36["2.36"]
    2_37["2.37"]
    2_38["2.38"]
    2_39["2.39"]
    2_40["2.40"]
    2_41["2.41"]
    2_42["2.42"]
    0_04(["0.04"])
    1_01(["1.01"])
    1_02(["1.02"])
    1_05(["1.05"])
    1_06(["1.06"])
    1_08(["1.08"])
    1_09(["1.09"])
    1_10(["1.10"])
    1_11(["1.11"])
    1_12(["1.12"])
    1_13(["1.13"])
    1_14(["1.14"])
    1_16(["1.16"])
    1_18(["1.18"])
    1_20(["1.20"])
    1_22(["1.22"])
    1_01 -.-> 2_01
    1_22 -.-> 2_01
    T1[Tome 1] -.-> 2_01
    1_05 -.-> 2_02
    2_01 --> 2_02
    1_05 -.-> 2_03
    2_02 --> 2_03
    1_13 -.-> 2_04
    2_02 --> 2_04
    2_03 --> 2_04
    1_06 -.-> 2_05
    2_05 --> 2_06
    2_05 --> 2_07
    2_06 --> 2_07
    1_12 -.-> 2_08
    2_05 --> 2_08
    2_06 --> 2_08
    1_06 -.-> 2_09
    2_05 --> 2_09
    2_06 --> 2_09
    2_07 --> 2_09
    2_08 --> 2_09
    2_05 --> 2_10
    2_06 --> 2_10
    2_07 --> 2_10
    2_08 --> 2_10
    2_09 --> 2_10
    1_08 -.-> 2_11
    2_04 --> 2_11
    1_02 -.-> 2_12
    2_05 --> 2_12
    2_05 --> 2_13
    2_13 --> 2_14
    2_14 --> 2_15
    2_08 --> 2_16
    2_13 --> 2_16
    2_14 --> 2_16
    2_15 --> 2_16
    2_13 --> 2_17
    2_14 --> 2_17
    2_15 --> 2_17
    2_16 --> 2_17
    1_08 -.-> 2_18
    2_12 --> 2_18
    1_12 -.-> 2_19
    1_14 -.-> 2_20
    2_05 --> 2_20
    2_09 --> 2_21
    2_20 --> 2_21
    1_14 -.-> 2_22
    2_20 --> 2_22
    2_21 --> 2_22
    2_21 --> 2_23
    2_11 --> 2_24
    2_13 --> 2_24
    2_05 --> 2_25
    0_04 -.-> 2_26
    1_16 -.-> 2_26
    1_16 -.-> 2_27
    2_12 --> 2_27
    1_10 -.-> 2_28
    2_27 --> 2_28
    1_08 -.-> 2_29
    1_09 -.-> 2_29
    1_11 -.-> 2_30
    1_12 -.-> 2_30
    2_28 --> 2_31
    2_31 --> 2_32
    2_12 --> 2_33
    2_29 --> 2_33
    2_32 --> 2_33
    1_18 -.-> 2_34
    2_32 --> 2_34
    2_13 --> 2_35
    2_14 --> 2_35
    2_15 --> 2_35
    2_16 --> 2_35
    2_22 --> 2_35
    2_05 --> 2_36
    2_35 --> 2_36
    0_04 -.-> 2_37
    1_20 -.-> 2_37
    2_37 --> 2_38
    1_20 -.-> 2_39
    2_37 --> 2_39
    2_11 --> 2_40
    2_38 --> 2_40
    2_05 --> 2_41
    2_06 --> 2_41
    2_07 --> 2_41
    2_08 --> 2_41
    2_09 --> 2_41
    2_10 --> 2_41
    2_11 --> 2_41
    2_12 --> 2_41
    2_13 --> 2_41
    2_14 --> 2_41
    2_15 --> 2_41
    2_16 --> 2_41
    2_17 --> 2_41
    2_18 --> 2_41
    2_29 --> 2_41
    T2[Tome 2] -.-> 2_42
```

## Tome 3 · CCIE et au-delà

```mermaid
graph LR
    3_01["3.01"]
    3_02["3.02"]
    3_03["3.03"]
    3_04["3.04"]
    3_05["3.05"]
    3_06["3.06"]
    3_07["3.07"]
    3_08["3.08"]
    3_09["3.09"]
    3_10["3.10"]
    3_11["3.11"]
    3_12["3.12"]
    3_13["3.13"]
    3_14["3.14"]
    3_15["3.15"]
    3_16["3.16"]
    3_17["3.17"]
    3_18["3.18"]
    3_19["3.19"]
    3_20["3.20"]
    3_21["3.21"]
    3_22["3.22"]
    3_23["3.23"]
    3_24["3.24"]
    3_25["3.25"]
    3_26["3.26"]
    3_27["3.27"]
    1_04(["1.04"])
    1_06(["1.06"])
    1_08(["1.08"])
    2_04(["2.04"])
    2_05(["2.05"])
    2_12(["2.12"])
    2_13(["2.13"])
    2_15(["2.15"])
    2_16(["2.16"])
    2_17(["2.17"])
    2_22(["2.22"])
    2_24(["2.24"])
    2_25(["2.25"])
    2_27(["2.27"])
    2_29(["2.29"])
    2_33(["2.33"])
    2_35(["2.35"])
    2_37(["2.37"])
    2_38(["2.38"])
    2_39(["2.39"])
    1_08 -.-> 3_01
    2_29 -.-> 3_01
    2_33 -.-> 3_01
    2_22 -.-> 3_02
    3_01 --> 3_02
    2_22 -.-> 3_03
    3_01 --> 3_03
    3_03 --> 3_04
    2_13 -.-> 3_05
    2_22 -.-> 3_05
    3_03 --> 3_05
    1_04 -.-> 3_06
    1_06 -.-> 3_06
    2_04 -.-> 3_06
    2_05 -.-> 3_07
    2_13 -.-> 3_07
    3_06 --> 3_07
    2_25 -.-> 3_08
    3_07 --> 3_08
    2_17 -.-> 3_09
    3_08 --> 3_09
    2_33 -.-> 3_10
    3_09 --> 3_10
    2_22 -.-> 3_11
    2_35 -.-> 3_11
    3_11 --> 3_12
    3_12 --> 3_13
    2_24 -.-> 3_14
    3_13 --> 3_14
    2_05 -.-> 3_15
    2_12 -.-> 3_16
    2_15 -.-> 3_16
    3_15 --> 3_16
    3_16 --> 3_17
    3_09 --> 3_18
    3_15 --> 3_18
    3_15 --> 3_19
    2_15 -.-> 3_20
    2_16 -.-> 3_20
    3_15 --> 3_20
    2_37 -.-> 3_21
    2_39 -.-> 3_21
    2_39 -.-> 3_22
    3_21 --> 3_22
    3_21 --> 3_23
    3_22 --> 3_23
    2_38 -.-> 3_24
    2_37 -.-> 3_25
    2_38 -.-> 3_25
    2_27 -.-> 3_26
    3_21 --> 3_26
    3_08 --> 3_27
    3_09 --> 3_27
    3_10 --> 3_27
    3_15 --> 3_27
```

## Tome 4 · Objectif CCIE

```mermaid
graph LR
    4_01["4.01"]
    4_02["4.02"]
    4_03["4.03"]
    4_04["4.04"]
    4_05["4.05"]
    4_06["4.06"]
    4_07["4.07"]
    4_08["4.08"]
    4_09["4.09"]
    4_10["4.10"]
    4_11["4.11"]
    4_12["4.12"]
    4_13["4.13"]
    4_14["4.14"]
    4_15["4.15"]
    4_16["4.16"]
    4_17["4.17"]
    4_18["4.18"]
    4_19["4.19"]
    4_20["4.20"]
    4_21["4.21"]
    4_22["4.22"]
    1_11(["1.11"])
    1_12(["1.12"])
    2_01(["2.01"])
    2_02(["2.02"])
    2_03(["2.03"])
    2_04(["2.04"])
    2_05(["2.05"])
    2_06(["2.06"])
    2_07(["2.07"])
    2_08(["2.08"])
    2_09(["2.09"])
    2_10(["2.10"])
    2_13(["2.13"])
    2_14(["2.14"])
    2_15(["2.15"])
    2_16(["2.16"])
    2_17(["2.17"])
    2_19(["2.19"])
    2_21(["2.21"])
    2_22(["2.22"])
    2_23(["2.23"])
    2_24(["2.24"])
    2_25(["2.25"])
    2_27(["2.27"])
    2_28(["2.28"])
    2_29(["2.29"])
    2_30(["2.30"])
    3_11(["3.11"])
    3_12(["3.12"])
    3_13(["3.13"])
    3_14(["3.14"])
    2_05 -.-> 4_01
    2_06 -.-> 4_01
    2_07 -.-> 4_01
    2_08 -.-> 4_01
    2_09 -.-> 4_02
    2_13 -.-> 4_03
    2_14 -.-> 4_03
    2_15 -.-> 4_03
    2_16 -.-> 4_03
    2_17 -.-> 4_03
    2_10 -.-> 4_04
    4_01 --> 4_04
    4_02 --> 4_04
    2_25 -.-> 4_05
    1_12 -.-> 4_06
    2_08 -.-> 4_06
    2_19 -.-> 4_06
    2_30 -.-> 4_06
    2_24 -.-> 4_07
    2_21 -.-> 4_08
    2_22 -.-> 4_08
    2_23 -.-> 4_08
    2_01 -.-> 4_09
    2_02 -.-> 4_09
    2_03 -.-> 4_09
    1_11 -.-> 4_10
    2_27 -.-> 4_10
    2_28 -.-> 4_10
    2_29 -.-> 4_10
    4_01 --> 4_11
    4_02 --> 4_11
    4_03 --> 4_11
    4_04 --> 4_11
    4_05 --> 4_11
    4_06 --> 4_11
    4_07 --> 4_11
    4_08 --> 4_11
    4_09 --> 4_11
    4_10 --> 4_11
    T2[Tome 2] -.-> 4_11
    T3[Tome 3] -.-> 4_11
    2_09 -.-> 4_12
    2_10 -.-> 4_12
    4_04 --> 4_12
    2_04 -.-> 4_13
    4_01 --> 4_13
    4_03 --> 4_13
    3_11 -.-> 4_14
    3_12 -.-> 4_14
    3_13 -.-> 4_14
    3_14 -.-> 4_14
    4_08 --> 4_14
    4_11 --> 4_14
    4_01 --> 4_15
    4_02 --> 4_15
    4_03 --> 4_15
    4_04 --> 4_15
    4_05 --> 4_15
    4_06 --> 4_15
    4_07 --> 4_15
    4_08 --> 4_15
    4_09 --> 4_15
    4_10 --> 4_15
    4_15 --> 4_16
    4_15 --> 4_17
    4_16 --> 4_17
    4_11 --> 4_18
    4_14 --> 4_18
    4_01 --> 4_19
    4_02 --> 4_19
    4_03 --> 4_19
    4_04 --> 4_19
    4_05 --> 4_19
    4_06 --> 4_19
    4_07 --> 4_19
    4_08 --> 4_19
    4_09 --> 4_19
    4_10 --> 4_19
    4_19 --> 4_20
    4_11 --> 4_21
    4_12 --> 4_21
    4_13 --> 4_21
    4_14 --> 4_21
    4_15 --> 4_21
    4_16 --> 4_21
    4_17 --> 4_21
    4_18 --> 4_21
    4_19 --> 4_21
    4_20 --> 4_21
    2_08 -.-> 4_22
    2_25 -.-> 4_22
    4_05 --> 4_22
```

## Fil rouge NetCorp

```mermaid
graph LR
    NC_01["NC.01"]
    NC_02["NC.02"]
    NC_03["NC.03"]
    NC_04["NC.04"]
    NC_05["NC.05"]
    NC_06["NC.06"]
    NC_07["NC.07"]
    NC_08["NC.08"]
    NC_09["NC.09"]
    NC_10["NC.10"]
    1_01(["1.01"])
    1_02(["1.02"])
    1_03(["1.03"])
    1_04(["1.04"])
    1_05(["1.05"])
    1_06(["1.06"])
    1_07(["1.07"])
    1_08(["1.08"])
    1_09(["1.09"])
    1_10(["1.10"])
    1_11(["1.11"])
    1_12(["1.12"])
    1_13(["1.13"])
    2_01(["2.01"])
    2_02(["2.02"])
    2_03(["2.03"])
    2_04(["2.04"])
    2_05(["2.05"])
    2_06(["2.06"])
    2_07(["2.07"])
    2_08(["2.08"])
    2_09(["2.09"])
    2_10(["2.10"])
    2_13(["2.13"])
    2_14(["2.14"])
    2_15(["2.15"])
    2_16(["2.16"])
    2_18(["2.18"])
    2_21(["2.21"])
    2_27(["2.27"])
    2_28(["2.28"])
    2_29(["2.29"])
    2_30(["2.30"])
    2_31(["2.31"])
    2_32(["2.32"])
    2_33(["2.33"])
    3_01(["3.01"])
    3_02(["3.02"])
    3_06(["3.06"])
    3_07(["3.07"])
    3_08(["3.08"])
    3_09(["3.09"])
    3_10(["3.10"])
    3_11(["3.11"])
    3_12(["3.12"])
    3_13(["3.13"])
    3_14(["3.14"])
    3_15(["3.15"])
    3_16(["3.16"])
    3_21(["3.21"])
    3_22(["3.22"])
    3_23(["3.23"])
    3_24(["3.24"])
    3_25(["3.25"])
    3_26(["3.26"])
    1_01 -.-> NC_01
    1_02 -.-> NC_01
    1_03 -.-> NC_01
    1_04 -.-> NC_01
    1_05 -.-> NC_01
    1_06 -.-> NC_01
    1_07 -.-> NC_01
    1_08 -.-> NC_01
    1_09 -.-> NC_02
    1_10 -.-> NC_02
    1_11 -.-> NC_02
    1_12 -.-> NC_02
    1_13 -.-> NC_02
    NC_01 --> NC_02
    2_01 -.-> NC_03
    2_02 -.-> NC_03
    2_03 -.-> NC_03
    2_04 -.-> NC_03
    2_05 -.-> NC_03
    2_06 -.-> NC_03
    2_07 -.-> NC_03
    2_08 -.-> NC_03
    2_09 -.-> NC_03
    NC_02 --> NC_03
    2_13 -.-> NC_04
    2_14 -.-> NC_04
    2_15 -.-> NC_04
    2_16 -.-> NC_04
    NC_03 --> NC_04
    2_10 -.-> NC_05
    2_21 -.-> NC_05
    3_01 -.-> NC_05
    3_02 -.-> NC_05
    NC_04 --> NC_05
    2_27 -.-> NC_06
    2_28 -.-> NC_06
    2_29 -.-> NC_06
    2_30 -.-> NC_06
    2_31 -.-> NC_06
    2_32 -.-> NC_06
    2_33 -.-> NC_06
    NC_05 --> NC_06
    2_10 -.-> NC_07
    2_18 -.-> NC_07
    NC_06 --> NC_07
    3_06 -.-> NC_08
    3_07 -.-> NC_08
    3_08 -.-> NC_08
    3_09 -.-> NC_08
    3_10 -.-> NC_08
    NC_07 --> NC_08
    3_11 -.-> NC_09
    3_12 -.-> NC_09
    3_13 -.-> NC_09
    3_14 -.-> NC_09
    3_15 -.-> NC_09
    3_16 -.-> NC_09
    NC_08 --> NC_09
    3_21 -.-> NC_10
    3_22 -.-> NC_10
    3_23 -.-> NC_10
    3_24 -.-> NC_10
    3_25 -.-> NC_10
    3_26 -.-> NC_10
    NC_09 --> NC_10
```

## Parcours Métier

```mermaid
graph LR
    M_01["M.01"]
    M_02["M.02"]
    M_03["M.03"]
    M_04["M.04"]
    M_05["M.05"]
    1_06(["1.06"])
    1_08(["1.08"])
    1_16(["1.16"])
    1_22(["1.22"])
    1_23(["1.23"])
    2_11(["2.11"])
    2_27(["2.27"])
    2_37(["2.37"])
    3_21(["3.21"])
    3_21 -.-> M_01
    T1[Tome 1] -.-> M_01
    1_06 -.-> M_02
    1_08 -.-> M_02
    2_11 -.-> M_02
    M_01 --> M_02
    1_22 -.-> M_03
    1_23 -.-> M_03
    M_01 --> M_03
    M_02 --> M_03
    1_16 -.-> M_04
    2_27 -.-> M_04
    2_37 -.-> M_04
    M_01 --> M_04
    M_02 --> M_04
    M_03 --> M_04
    M_01 --> M_05
    M_02 --> M_05
    M_03 --> M_05
    M_04 --> M_05
```

## Table

| Lab | Suppose | Sert ensuite à |
|---|---|---|
| [0.01](../tome-0-fondations/0.01-prise-en-main-eve/) Prise en main d'EVE-NG et réseau de management | — | [0.02](../tome-0-fondations/0.02-cli-ios-xe/), [0.03](../tome-0-fondations/0.03-wireshark/), [0.04](../tome-0-fondations/0.04-linux-reseau/), [1.19](../tome-1-ccna/1.19-virtualisation/) |
| [0.02](../tome-0-fondations/0.02-cli-ios-xe/) La CLI Cisco IOS-XE | [0.01](../tome-0-fondations/0.01-prise-en-main-eve/) | [0.03](../tome-0-fondations/0.03-wireshark/), [0.04](../tome-0-fondations/0.04-linux-reseau/), [1.10](../tome-1-ccna/1.10-aaa-radius/) |
| [0.03](../tome-0-fondations/0.03-wireshark/) Analyser le trafic avec Wireshark | [0.01](../tome-0-fondations/0.01-prise-en-main-eve/), [0.02](../tome-0-fondations/0.02-cli-ios-xe/) | [0.04](../tome-0-fondations/0.04-linux-reseau/), [1.14](../tome-1-ccna/1.14-vpn-ipsec/), [1.26](../tome-1-ccna/1.26-principes-sans-fil/) |
| [0.04](../tome-0-fondations/0.04-linux-reseau/) Linux pour l'ingénieur réseau | [0.01](../tome-0-fondations/0.01-prise-en-main-eve/), [0.02](../tome-0-fondations/0.02-cli-ios-xe/), [0.03](../tome-0-fondations/0.03-wireshark/) | [1.10](../tome-1-ccna/1.10-aaa-radius/), [1.15](../tome-1-ccna/1.15-dns-bind9/), [1.16](../tome-1-ccna/1.16-supervision/), [1.19](../tome-1-ccna/1.19-virtualisation/), [1.20](../tome-1-ccna/1.20-automatisation/), [2.26](../tome-2-ccnp/2.26-span-netflow/), [2.37](../tome-2-ccnp/2.37-python-netmiko/) |
| [1.01](../tome-1-ccna/1.01-vlans-trunks/) VLAN, trunks 802.1Q et CDP/LLDP | Tome 0 | [1.02](../tome-1-ccna/1.02-inter-vlan/), [1.03](../tome-1-ccna/1.03-rapid-pvst/), [1.04](../tome-1-ccna/1.04-etherchannel/), [1.11](../tome-1-ccna/1.11-securite-l2/), [1.17](../tome-1-ccna/1.17-ports-telephonie/), [1.22](../tome-1-ccna/1.22-depannage-l2/), [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.01](../tome-2-ccnp/2.01-trunks-vtp/), [NC.01](../fil-rouge-netcorp/netcorp-01-premier-bureau/) |
| [1.02](../tome-1-ccna/1.02-inter-vlan/) Routage inter-VLAN : router-on-a-stick puis switch L3 | [1.01](../tome-1-ccna/1.01-vlans-trunks/) | [1.03](../tome-1-ccna/1.03-rapid-pvst/), [1.04](../tome-1-ccna/1.04-etherchannel/), [1.07](../tome-1-ccna/1.07-services-ip/), [1.13](../tome-1-ccna/1.13-hsrp-vrrp/), [1.17](../tome-1-ccna/1.17-ports-telephonie/), [1.18](../tome-1-ccna/1.18-sans-fil/), [1.22](../tome-1-ccna/1.22-depannage-l2/), [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.12](../tome-2-ccnp/2.12-vrf-lite/), [NC.01](../fil-rouge-netcorp/netcorp-01-premier-bureau/) |
| [1.03](../tome-1-ccna/1.03-rapid-pvst/) Spanning Tree : Rapid PVST+ et protections | [1.01](../tome-1-ccna/1.01-vlans-trunks/), [1.02](../tome-1-ccna/1.02-inter-vlan/) | [1.04](../tome-1-ccna/1.04-etherchannel/), [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [NC.01](../fil-rouge-netcorp/netcorp-01-premier-bureau/) |
| [1.04](../tome-1-ccna/1.04-etherchannel/) EtherChannel : LACP, PAgP et statique, en L2 et en L3 | [1.01](../tome-1-ccna/1.01-vlans-trunks/), [1.02](../tome-1-ccna/1.02-inter-vlan/), [1.03](../tome-1-ccna/1.03-rapid-pvst/) | [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [3.06](../tome-3-ccie/3.06-nxos-vpc/), [NC.01](../fil-rouge-netcorp/netcorp-01-premier-bureau/) |
| [1.05](../tome-1-ccna/1.05-adressage-statique/) Adressage IPv4/IPv6 et routage statique | Tome 0 | [1.06](../tome-1-ccna/1.06-ospfv2/), [1.08](../tome-1-ccna/1.08-nat-pat/), [1.09](../tome-1-ccna/1.09-acl/), [1.12](../tome-1-ccna/1.12-ipv6/), [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.02](../tome-2-ccnp/2.02-mst/), [2.03](../tome-2-ccnp/2.03-protections-stp/), [NC.01](../fil-rouge-netcorp/netcorp-01-premier-bureau/) |
| [1.06](../tome-1-ccna/1.06-ospfv2/) OSPFv2 en zone unique | [1.05](../tome-1-ccna/1.05-adressage-statique/) | [1.07](../tome-1-ccna/1.07-services-ip/), [1.09](../tome-1-ccna/1.09-acl/), [1.12](../tome-1-ccna/1.12-ipv6/), [1.13](../tome-1-ccna/1.13-hsrp-vrrp/), [1.14](../tome-1-ccna/1.14-vpn-ipsec/), [1.21](../tome-1-ccna/1.21-ia-ingenieur-reseau/), [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.05](../tome-2-ccnp/2.05-ospf-multizone/), [2.09](../tome-2-ccnp/2.09-eigrp/), [3.06](../tome-3-ccie/3.06-nxos-vpc/), [NC.01](../fil-rouge-netcorp/netcorp-01-premier-bureau/), [M.02](../parcours-metier/m02-gerer-un-changement/) |
| [1.07](../tome-1-ccna/1.07-services-ip/) Services IP : DHCP et relais, DNS, NTP, Syslog | [1.02](../tome-1-ccna/1.02-inter-vlan/), [1.06](../tome-1-ccna/1.06-ospfv2/), Tome 0 | [1.11](../tome-1-ccna/1.11-securite-l2/), [1.15](../tome-1-ccna/1.15-dns-bind9/), [1.16](../tome-1-ccna/1.16-supervision/), [1.17](../tome-1-ccna/1.17-ports-telephonie/), [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [NC.01](../fil-rouge-netcorp/netcorp-01-premier-bureau/) |
| [1.08](../tome-1-ccna/1.08-nat-pat/) NAT statique, NAT dynamique et PAT | [1.05](../tome-1-ccna/1.05-adressage-statique/) | [1.14](../tome-1-ccna/1.14-vpn-ipsec/), [1.19](../tome-1-ccna/1.19-virtualisation/), [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.11](../tome-2-ccnp/2.11-pbr-ipsla/), [2.18](../tome-2-ccnp/2.18-nat-avancee/), [2.29](../tome-2-ccnp/2.29-acl-urpf-copp/), [3.01](../tome-3-ccie/3.01-asav-nat-politiques/), [NC.01](../fil-rouge-netcorp/netcorp-01-premier-bureau/), [M.02](../parcours-metier/m02-gerer-un-changement/) |
| [1.09](../tome-1-ccna/1.09-acl/) Listes de contrôle d'accès IPv4 | [1.05](../tome-1-ccna/1.05-adressage-statique/), [1.06](../tome-1-ccna/1.06-ospfv2/) | [1.21](../tome-1-ccna/1.21-ia-ingenieur-reseau/), [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.29](../tome-2-ccnp/2.29-acl-urpf-copp/), [NC.02](../fil-rouge-netcorp/netcorp-02-la-croissance/) |
| [1.10](../tome-1-ccna/1.10-aaa-radius/) Accès sécurisé : SSH, AAA local et RADIUS | [0.02](../tome-0-fondations/0.02-cli-ios-xe/), [0.04](../tome-0-fondations/0.04-linux-reseau/) | [1.15](../tome-1-ccna/1.15-dns-bind9/), [1.16](../tome-1-ccna/1.16-supervision/), [1.18](../tome-1-ccna/1.18-sans-fil/), [1.20](../tome-1-ccna/1.20-automatisation/), [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.28](../tome-2-ccnp/2.28-aaa-tacacs-radius/), [NC.02](../fil-rouge-netcorp/netcorp-02-la-croissance/) |
| [1.11](../tome-1-ccna/1.11-securite-l2/) Sécurité L2 : DHCP snooping, DAI et port-security | [1.01](../tome-1-ccna/1.01-vlans-trunks/), [1.07](../tome-1-ccna/1.07-services-ip/) | [1.22](../tome-1-ccna/1.22-depannage-l2/), [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.30](../tome-2-ccnp/2.30-ipv6-fhs/), [4.10](../tome-4-objectif-ccie/4.10-securite-infrastructure/), [NC.02](../fil-rouge-netcorp/netcorp-02-la-croissance/) |
| [1.12](../tome-1-ccna/1.12-ipv6/) IPv6 : EUI-64, SLAAC, DHCPv6 et OSPFv3 | [1.05](../tome-1-ccna/1.05-adressage-statique/), [1.06](../tome-1-ccna/1.06-ospfv2/) | [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.08](../tome-2-ccnp/2.08-ospfv3-af/), [2.19](../tome-2-ccnp/2.19-ipv6-avance/), [2.30](../tome-2-ccnp/2.30-ipv6-fhs/), [4.06](../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/), [NC.02](../fil-rouge-netcorp/netcorp-02-la-croissance/) |
| [1.13](../tome-1-ccna/1.13-hsrp-vrrp/) Redondance de passerelle : HSRP et VRRP | [1.02](../tome-1-ccna/1.02-inter-vlan/), [1.06](../tome-1-ccna/1.06-ospfv2/) | [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.04](../tome-2-ccnp/2.04-campus-fhrp/), [NC.02](../fil-rouge-netcorp/netcorp-02-la-croissance/) |
| [1.14](../tome-1-ccna/1.14-vpn-ipsec/) VPN IPsec site à site : crypto map et VTI | [0.03](../tome-0-fondations/0.03-wireshark/), [1.06](../tome-1-ccna/1.06-ospfv2/), [1.08](../tome-1-ccna/1.08-nat-pat/) | [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.20](../tome-2-ccnp/2.20-gre/), [2.22](../tome-2-ccnp/2.22-ipsec-flexvpn/) |
| [1.15](../tome-1-ccna/1.15-dns-bind9/) Un vrai serveur DNS : bind9 | [0.04](../tome-0-fondations/0.04-linux-reseau/), [1.07](../tome-1-ccna/1.07-services-ip/), [1.10](../tome-1-ccna/1.10-aaa-radius/) | [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/) |
| [1.16](../tome-1-ccna/1.16-supervision/) Supervision : Syslog, SNMP et sauvegarde des configurations | [0.04](../tome-0-fondations/0.04-linux-reseau/), [1.07](../tome-1-ccna/1.07-services-ip/), [1.10](../tome-1-ccna/1.10-aaa-radius/) | [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.26](../tome-2-ccnp/2.26-span-netflow/), [2.27](../tome-2-ccnp/2.27-gestion-securisee/), [M.04](../parcours-metier/m04-exploitation-conformite/) |
| [1.17](../tome-1-ccna/1.17-ports-telephonie/) Ports d'extrémité et téléphonie IP | [1.01](../tome-1-ccna/1.01-vlans-trunks/), [1.02](../tome-1-ccna/1.02-inter-vlan/), [1.07](../tome-1-ccna/1.07-services-ip/) | [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/) |
| [1.18](../tome-1-ccna/1.18-sans-fil/) Réseaux sans fil : notions RF et contrôleur 9800-CL | [1.02](../tome-1-ccna/1.02-inter-vlan/), [1.10](../tome-1-ccna/1.10-aaa-radius/) | [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [1.26](../tome-1-ccna/1.26-principes-sans-fil/), [2.34](../tome-2-ccnp/2.34-sans-fil-9800/) |
| [1.19](../tome-1-ccna/1.19-virtualisation/) Virtualisation et conteneurs : VM, Docker et réseaux virtuels | [0.01](../tome-0-fondations/0.01-prise-en-main-eve/), [0.04](../tome-0-fondations/0.04-linux-reseau/), [1.08](../tome-1-ccna/1.08-nat-pat/) | [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/) |
| [1.20](../tome-1-ccna/1.20-automatisation/) Gestion du réseau : JSON, API REST et Ansible | [0.04](../tome-0-fondations/0.04-linux-reseau/), [1.10](../tome-1-ccna/1.10-aaa-radius/) | [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.37](../tome-2-ccnp/2.37-python-netmiko/), [2.39](../tome-2-ccnp/2.39-ansible/) |
| [1.21](../tome-1-ccna/1.21-ia-ingenieur-reseau/) L'IA au service de l'ingénieur réseau : utiliser, vérifier, protéger | [1.06](../tome-1-ccna/1.06-ospfv2/), [1.09](../tome-1-ccna/1.09-acl/) | [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/) |
| [1.22](../tome-1-ccna/1.22-depannage-l2/) Dépannage des interfaces et de la couche 2 | [1.01](../tome-1-ccna/1.01-vlans-trunks/), [1.02](../tome-1-ccna/1.02-inter-vlan/), [1.11](../tome-1-ccna/1.11-securite-l2/) | [1.23](../tome-1-ccna/1.23-tickets-ccna/), [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [2.01](../tome-2-ccnp/2.01-trunks-vtp/), [M.03](../parcours-metier/m03-methodologie-depannage/) |
| [1.23](../tome-1-ccna/1.23-tickets-ccna/) Tickets de dépannage CCNA | [1.01](../tome-1-ccna/1.01-vlans-trunks/), [1.02](../tome-1-ccna/1.02-inter-vlan/), [1.03](../tome-1-ccna/1.03-rapid-pvst/), [1.04](../tome-1-ccna/1.04-etherchannel/), [1.05](../tome-1-ccna/1.05-adressage-statique/), [1.06](../tome-1-ccna/1.06-ospfv2/), [1.07](../tome-1-ccna/1.07-services-ip/), [1.08](../tome-1-ccna/1.08-nat-pat/), [1.09](../tome-1-ccna/1.09-acl/), [1.10](../tome-1-ccna/1.10-aaa-radius/), [1.11](../tome-1-ccna/1.11-securite-l2/), [1.12](../tome-1-ccna/1.12-ipv6/), [1.13](../tome-1-ccna/1.13-hsrp-vrrp/), [1.14](../tome-1-ccna/1.14-vpn-ipsec/), [1.15](../tome-1-ccna/1.15-dns-bind9/), [1.16](../tome-1-ccna/1.16-supervision/), [1.17](../tome-1-ccna/1.17-ports-telephonie/), [1.18](../tome-1-ccna/1.18-sans-fil/), [1.19](../tome-1-ccna/1.19-virtualisation/), [1.20](../tome-1-ccna/1.20-automatisation/), [1.21](../tome-1-ccna/1.21-ia-ingenieur-reseau/), [1.22](../tome-1-ccna/1.22-depannage-l2/) | [1.25](../tome-1-ccna/1.25-reflexes-depannage/), [M.03](../parcours-metier/m03-methodologie-depannage/) |
| [1.24](../tome-1-ccna/1.24-examen-blanc-ccna/) Examen blanc pratique CCNA : l'agence de Bordeaux | Tome 1 | — |
| [1.25](../tome-1-ccna/1.25-reflexes-depannage/) Réflexes de dépannage : dix mini-pannes en cinq minutes | [1.01](../tome-1-ccna/1.01-vlans-trunks/), [1.02](../tome-1-ccna/1.02-inter-vlan/), [1.03](../tome-1-ccna/1.03-rapid-pvst/), [1.04](../tome-1-ccna/1.04-etherchannel/), [1.05](../tome-1-ccna/1.05-adressage-statique/), [1.06](../tome-1-ccna/1.06-ospfv2/), [1.07](../tome-1-ccna/1.07-services-ip/), [1.08](../tome-1-ccna/1.08-nat-pat/), [1.09](../tome-1-ccna/1.09-acl/), [1.10](../tome-1-ccna/1.10-aaa-radius/), [1.11](../tome-1-ccna/1.11-securite-l2/), [1.12](../tome-1-ccna/1.12-ipv6/), [1.13](../tome-1-ccna/1.13-hsrp-vrrp/), [1.14](../tome-1-ccna/1.14-vpn-ipsec/), [1.15](../tome-1-ccna/1.15-dns-bind9/), [1.16](../tome-1-ccna/1.16-supervision/), [1.17](../tome-1-ccna/1.17-ports-telephonie/), [1.18](../tome-1-ccna/1.18-sans-fil/), [1.19](../tome-1-ccna/1.19-virtualisation/), [1.20](../tome-1-ccna/1.20-automatisation/), [1.21](../tome-1-ccna/1.21-ia-ingenieur-reseau/), [1.22](../tome-1-ccna/1.22-depannage-l2/), [1.23](../tome-1-ccna/1.23-tickets-ccna/) | — |
| [1.26](../tome-1-ccna/1.26-principes-sans-fil/) Principes du sans-fil : RF, trames 802.11, sécurité WPA2/WPA3 et plan de canaux | [0.03](../tome-0-fondations/0.03-wireshark/), [1.18](../tome-1-ccna/1.18-sans-fil/) | — |
| [2.01](../tome-2-ccnp/2.01-trunks-vtp/) Trunks et VTP : DTP, VTPv3 et VLAN étendus | [1.01](../tome-1-ccna/1.01-vlans-trunks/), [1.22](../tome-1-ccna/1.22-depannage-l2/), Tome 1 | [2.02](../tome-2-ccnp/2.02-mst/), [4.09](../tome-4-objectif-ccie/4.09-commutation-mst-pvst/), [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) |
| [2.02](../tome-2-ccnp/2.02-mst/) MST : région, instances et interopérabilité avec Rapid PVST+ | [1.05](../tome-1-ccna/1.05-adressage-statique/), [2.01](../tome-2-ccnp/2.01-trunks-vtp/) | [2.03](../tome-2-ccnp/2.03-protections-stp/), [2.04](../tome-2-ccnp/2.04-campus-fhrp/), [4.09](../tome-4-objectif-ccie/4.09-commutation-mst-pvst/), [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) |
| [2.03](../tome-2-ccnp/2.03-protections-stp/) Spanning tree : optimisation, protections et dépannage | [1.05](../tome-1-ccna/1.05-adressage-statique/), [2.02](../tome-2-ccnp/2.02-mst/) | [2.04](../tome-2-ccnp/2.04-campus-fhrp/), [4.09](../tome-4-objectif-ccie/4.09-commutation-mst-pvst/), [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) |
| [2.04](../tome-2-ccnp/2.04-campus-fhrp/) Campus : HSRP avec suivi IP SLA, VRRPv3 et GLBP | [1.13](../tome-1-ccna/1.13-hsrp-vrrp/), [2.02](../tome-2-ccnp/2.02-mst/), [2.03](../tome-2-ccnp/2.03-protections-stp/) | [2.11](../tome-2-ccnp/2.11-pbr-ipsla/), [3.06](../tome-3-ccie/3.06-nxos-vpc/), [4.13](../tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/), [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) |
| [2.05](../tome-2-ccnp/2.05-ospf-multizone/) OSPF multizone : rôles des routeurs et types de LSA | [1.06](../tome-1-ccna/1.06-ospfv2/) | [2.06](../tome-2-ccnp/2.06-ospf-zones-speciales/), [2.07](../tome-2-ccnp/2.07-ospf-securite-filtrage/), [2.08](../tome-2-ccnp/2.08-ospfv3-af/), [2.09](../tome-2-ccnp/2.09-eigrp/), [2.10](../tome-2-ccnp/2.10-redistribution/), [2.12](../tome-2-ccnp/2.12-vrf-lite/), [2.13](../tome-2-ccnp/2.13-bgp-sessions/), [2.20](../tome-2-ccnp/2.20-gre/), [2.25](../tome-2-ccnp/2.25-multicast/), [2.36](../tome-2-ccnp/2.36-lisp-vxlan/), [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [3.07](../tome-3-ccie/3.07-nxos-ospf-bgp/), [3.15](../tome-3-ccie/3.15-mpls-isis-ldp/), [4.01](../tome-4-objectif-ccie/4.01-ospf-profondeur/), [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) |
| [2.06](../tome-2-ccnp/2.06-ospf-zones-speciales/) OSPF : zones stub, totally stubby, NSSA et résumés | [2.05](../tome-2-ccnp/2.05-ospf-multizone/) | [2.07](../tome-2-ccnp/2.07-ospf-securite-filtrage/), [2.08](../tome-2-ccnp/2.08-ospfv3-af/), [2.09](../tome-2-ccnp/2.09-eigrp/), [2.10](../tome-2-ccnp/2.10-redistribution/), [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [4.01](../tome-4-objectif-ccie/4.01-ospf-profondeur/), [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) |
| [2.07](../tome-2-ccnp/2.07-ospf-securite-filtrage/) OSPF : lien virtuel, authentification et filtrage | [2.05](../tome-2-ccnp/2.05-ospf-multizone/), [2.06](../tome-2-ccnp/2.06-ospf-zones-speciales/) | [2.09](../tome-2-ccnp/2.09-eigrp/), [2.10](../tome-2-ccnp/2.10-redistribution/), [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [4.01](../tome-4-objectif-ccie/4.01-ospf-profondeur/), [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) |
| [2.08](../tome-2-ccnp/2.08-ospfv3-af/) OSPFv3 avec familles d'adresses (IPv4 et IPv6) | [1.12](../tome-1-ccna/1.12-ipv6/), [2.05](../tome-2-ccnp/2.05-ospf-multizone/), [2.06](../tome-2-ccnp/2.06-ospf-zones-speciales/) | [2.09](../tome-2-ccnp/2.09-eigrp/), [2.10](../tome-2-ccnp/2.10-redistribution/), [2.16](../tome-2-ccnp/2.16-bgp-double-raccordement/), [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [4.01](../tome-4-objectif-ccie/4.01-ospf-profondeur/), [4.06](../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/), [4.22](../tome-4-objectif-ccie/4.22-multicast-l2-bidir-ipv6/), [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) |
| [2.09](../tome-2-ccnp/2.09-eigrp/) EIGRP classique puis nommé : DUAL, partage inégal, stub et résumés | [1.06](../tome-1-ccna/1.06-ospfv2/), [2.05](../tome-2-ccnp/2.05-ospf-multizone/), [2.06](../tome-2-ccnp/2.06-ospf-zones-speciales/), [2.07](../tome-2-ccnp/2.07-ospf-securite-filtrage/), [2.08](../tome-2-ccnp/2.08-ospfv3-af/) | [2.10](../tome-2-ccnp/2.10-redistribution/), [2.21](../tome-2-ccnp/2.21-dmvpn/), [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [4.02](../tome-4-objectif-ccie/4.02-eigrp-profondeur/), [4.12](../tome-4-objectif-ccie/4.12-migration-sans-coupure/), [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) |
| [2.10](../tome-2-ccnp/2.10-redistribution/) Redistribution mutuelle et contrôle des routes | [2.05](../tome-2-ccnp/2.05-ospf-multizone/), [2.06](../tome-2-ccnp/2.06-ospf-zones-speciales/), [2.07](../tome-2-ccnp/2.07-ospf-securite-filtrage/), [2.08](../tome-2-ccnp/2.08-ospfv3-af/), [2.09](../tome-2-ccnp/2.09-eigrp/) | [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [4.04](../tome-4-objectif-ccie/4.04-redistribution-multipoint/), [4.12](../tome-4-objectif-ccie/4.12-migration-sans-coupure/), [NC.05](../fil-rouge-netcorp/netcorp-05-les-agences/), [NC.07](../fil-rouge-netcorp/netcorp-07-le-rachat/) |
| [2.11](../tome-2-ccnp/2.11-pbr-ipsla/) Deux opérateurs : IP SLA, routes suivies, NAT par route map et PBR | [1.08](../tome-1-ccna/1.08-nat-pat/), [2.04](../tome-2-ccnp/2.04-campus-fhrp/) | [2.24](../tome-2-ccnp/2.24-qos/), [2.40](../tome-2-ccnp/2.40-eem-guestshell-telemetrie/), [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [M.02](../parcours-metier/m02-gerer-un-changement/) |
| [2.12](../tome-2-ccnp/2.12-vrf-lite/) VRF-Lite : tables de routage séparées et fuite de routes | [1.02](../tome-1-ccna/1.02-inter-vlan/), [2.05](../tome-2-ccnp/2.05-ospf-multizone/) | [2.18](../tome-2-ccnp/2.18-nat-avancee/), [2.27](../tome-2-ccnp/2.27-gestion-securisee/), [2.33](../tome-2-ccnp/2.33-segmentation/), [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [3.16](../tome-3-ccie/3.16-mpls-l3vpn/) |
| [2.13](../tome-2-ccnp/2.13-bgp-sessions/) BGP : sessions eBGP et iBGP | [2.05](../tome-2-ccnp/2.05-ospf-multizone/) | [2.14](../tome-2-ccnp/2.14-bgp-attributs/), [2.16](../tome-2-ccnp/2.16-bgp-double-raccordement/), [2.17](../tome-2-ccnp/2.17-bgp-rr-ipv6/), [2.24](../tome-2-ccnp/2.24-qos/), [2.35](../tome-2-ccnp/2.35-architectures-cloud/), [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [3.05](../tome-3-ccie/3.05-interop-ipsec-bgp/), [3.07](../tome-3-ccie/3.07-nxos-ospf-bgp/), [4.03](../tome-4-objectif-ccie/4.03-bgp-profondeur/), [NC.04](../fil-rouge-netcorp/netcorp-04-deux-operateurs/) |
| [2.14](../tome-2-ccnp/2.14-bgp-attributs/) BGP : attributs et choix du meilleur chemin | [2.13](../tome-2-ccnp/2.13-bgp-sessions/) | [2.15](../tome-2-ccnp/2.15-bgp-filtrage/), [2.16](../tome-2-ccnp/2.16-bgp-double-raccordement/), [2.17](../tome-2-ccnp/2.17-bgp-rr-ipv6/), [2.35](../tome-2-ccnp/2.35-architectures-cloud/), [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [4.03](../tome-4-objectif-ccie/4.03-bgp-profondeur/), [NC.04](../fil-rouge-netcorp/netcorp-04-deux-operateurs/) |
| [2.15](../tome-2-ccnp/2.15-bgp-filtrage/) BGP : filtrage, listes de préfixes, AS-path et communautés | [2.14](../tome-2-ccnp/2.14-bgp-attributs/) | [2.16](../tome-2-ccnp/2.16-bgp-double-raccordement/), [2.17](../tome-2-ccnp/2.17-bgp-rr-ipv6/), [2.35](../tome-2-ccnp/2.35-architectures-cloud/), [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [3.16](../tome-3-ccie/3.16-mpls-l3vpn/), [3.20](../tome-3-ccie/3.20-bgp-operateur/), [4.03](../tome-4-objectif-ccie/4.03-bgp-profondeur/), [NC.04](../fil-rouge-netcorp/netcorp-04-deux-operateurs/) |
| [2.16](../tome-2-ccnp/2.16-bgp-double-raccordement/) BGP : double raccordement Internet en double pile | [2.08](../tome-2-ccnp/2.08-ospfv3-af/), [2.13](../tome-2-ccnp/2.13-bgp-sessions/), [2.14](../tome-2-ccnp/2.14-bgp-attributs/), [2.15](../tome-2-ccnp/2.15-bgp-filtrage/) | [2.17](../tome-2-ccnp/2.17-bgp-rr-ipv6/), [2.35](../tome-2-ccnp/2.35-architectures-cloud/), [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [3.20](../tome-3-ccie/3.20-bgp-operateur/), [4.03](../tome-4-objectif-ccie/4.03-bgp-profondeur/), [NC.04](../fil-rouge-netcorp/netcorp-04-deux-operateurs/) |
| [2.17](../tome-2-ccnp/2.17-bgp-rr-ipv6/) BGP : réflecteurs de routes et MP-BGP IPv6 | [2.13](../tome-2-ccnp/2.13-bgp-sessions/), [2.14](../tome-2-ccnp/2.14-bgp-attributs/), [2.15](../tome-2-ccnp/2.15-bgp-filtrage/), [2.16](../tome-2-ccnp/2.16-bgp-double-raccordement/) | [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [3.09](../tome-3-ccie/3.09-vxlan-bgp-evpn/), [4.03](../tome-4-objectif-ccie/4.03-bgp-profondeur/) |
| [2.18](../tome-2-ccnp/2.18-nat-avancee/) NAT avancée : NAT dans les VRF et NAT64 | [1.08](../tome-1-ccna/1.08-nat-pat/), [2.12](../tome-2-ccnp/2.12-vrf-lite/) | [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [NC.07](../fil-rouge-netcorp/netcorp-07-le-rachat/) |
| [2.19](../tome-2-ccnp/2.19-ipv6-avance/) IPv6 avancé : délégation de préfixe, options DHCPv6 et tunnel 6in4 | [1.12](../tome-1-ccna/1.12-ipv6/) | [4.06](../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/) |
| [2.20](../tome-2-ccnp/2.20-gre/) Tunnels GRE : routage par-dessus, routage récursif et MTU | [1.14](../tome-1-ccna/1.14-vpn-ipsec/), [2.05](../tome-2-ccnp/2.05-ospf-multizone/) | [2.21](../tome-2-ccnp/2.21-dmvpn/), [2.22](../tome-2-ccnp/2.22-ipsec-flexvpn/) |
| [2.21](../tome-2-ccnp/2.21-dmvpn/) DMVPN : phases 1, 2 et 3, protégé par IPsec | [2.09](../tome-2-ccnp/2.09-eigrp/), [2.20](../tome-2-ccnp/2.20-gre/) | [2.22](../tome-2-ccnp/2.22-ipsec-flexvpn/), [2.23](../tome-2-ccnp/2.23-depannage-vpn/), [4.08](../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/), [NC.05](../fil-rouge-netcorp/netcorp-05-les-agences/) |
| [2.22](../tome-2-ccnp/2.22-ipsec-flexvpn/) IPsec avancé : VTI, IKEv2 et FlexVPN | [1.14](../tome-1-ccna/1.14-vpn-ipsec/), [2.20](../tome-2-ccnp/2.20-gre/), [2.21](../tome-2-ccnp/2.21-dmvpn/) | [2.35](../tome-2-ccnp/2.35-architectures-cloud/), [3.02](../tome-3-ccie/3.02-asav-vpn-ha/), [3.03](../tome-3-ccie/3.03-fortigate-politiques-vpn/), [3.05](../tome-3-ccie/3.05-interop-ipsec-bgp/), [3.11](../tome-3-ccie/3.11-sdwan-controleurs/), [4.08](../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/) |
| [2.23](../tome-2-ccnp/2.23-depannage-vpn/) Dépannage des VPN : DMVPN, NHRP, IKEv2 et IPsec | [2.21](../tome-2-ccnp/2.21-dmvpn/) | [4.08](../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/) |
| [2.24](../tome-2-ccnp/2.24-qos/) QoS : classification, marquage, files d'attente et lissage | [2.11](../tome-2-ccnp/2.11-pbr-ipsla/), [2.13](../tome-2-ccnp/2.13-bgp-sessions/) | [3.14](../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/), [4.07](../tome-4-objectif-ccie/4.07-qos-bout-en-bout/) |
| [2.25](../tome-2-ccnp/2.25-multicast/) Multicast : IGMP, PIM-SM, RPF et SSM | [2.05](../tome-2-ccnp/2.05-ospf-multizone/) | [3.08](../tome-3-ccie/3.08-vxlan-flood-learn/), [4.05](../tome-4-objectif-ccie/4.05-multicast-avance/), [4.22](../tome-4-objectif-ccie/4.22-multicast-l2-bidir-ipv6/) |
| [2.26](../tome-2-ccnp/2.26-span-netflow/) Observer le trafic : SPAN, RSPAN, ERSPAN, Flexible NetFlow et debug conditionnel | [0.04](../tome-0-fondations/0.04-linux-reseau/), [1.16](../tome-1-ccna/1.16-supervision/) | — |
| [2.27](../tome-2-ccnp/2.27-gestion-securisee/) Gestion sécurisée : VRF de gestion, SSH, NTP authentifié, Syslog et SNMPv3 avancés | [1.16](../tome-1-ccna/1.16-supervision/), [2.12](../tome-2-ccnp/2.12-vrf-lite/) | [2.28](../tome-2-ccnp/2.28-aaa-tacacs-radius/), [3.26](../tome-3-ccie/3.26-supervision-librenms/), [4.10](../tome-4-objectif-ccie/4.10-securite-infrastructure/), [NC.06](../fil-rouge-netcorp/netcorp-06-la-securisation/), [M.04](../parcours-metier/m04-exploitation-conformite/) |
| [2.28](../tome-2-ccnp/2.28-aaa-tacacs-radius/) AAA avancé : TACACS+ et RADIUS avec des serveurs Linux | [1.10](../tome-1-ccna/1.10-aaa-radius/), [2.27](../tome-2-ccnp/2.27-gestion-securisee/) | [2.31](../tome-2-ccnp/2.31-ise-premiers-pas/), [4.10](../tome-4-objectif-ccie/4.10-securite-infrastructure/), [NC.06](../fil-rouge-netcorp/netcorp-06-la-securisation/) |
| [2.29](../tome-2-ccnp/2.29-acl-urpf-copp/) Protéger l'infrastructure : ACL avancées, uRPF et CoPP | [1.08](../tome-1-ccna/1.08-nat-pat/), [1.09](../tome-1-ccna/1.09-acl/) | [2.33](../tome-2-ccnp/2.33-segmentation/), [2.41](../tome-2-ccnp/2.41-tickets-enarsi/), [3.01](../tome-3-ccie/3.01-asav-nat-politiques/), [4.10](../tome-4-objectif-ccie/4.10-securite-infrastructure/), [NC.06](../fil-rouge-netcorp/netcorp-06-la-securisation/) |
| [2.30](../tome-2-ccnp/2.30-ipv6-fhs/) IPv6 First Hop Security : RA Guard, DHCPv6 Guard et Source Guard | [1.11](../tome-1-ccna/1.11-securite-l2/), [1.12](../tome-1-ccna/1.12-ipv6/) | [4.06](../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/), [NC.06](../fil-rouge-netcorp/netcorp-06-la-securisation/) |
| [2.31](../tome-2-ccnp/2.31-ise-premiers-pas/) Cisco ISE : déploiement et administration des équipements (TACACS+) | [2.28](../tome-2-ccnp/2.28-aaa-tacacs-radius/) | [2.32](../tome-2-ccnp/2.32-dot1x-mab-ise/), [NC.06](../fil-rouge-netcorp/netcorp-06-la-securisation/) |
| [2.32](../tome-2-ccnp/2.32-dot1x-mab-ise/) Contrôle d'accès au réseau : 802.1X, MAB et VLAN dynamiques avec ISE | [2.31](../tome-2-ccnp/2.31-ise-premiers-pas/) | [2.33](../tome-2-ccnp/2.33-segmentation/), [2.34](../tome-2-ccnp/2.34-sans-fil-9800/), [NC.06](../fil-rouge-netcorp/netcorp-06-la-securisation/) |
| [2.33](../tome-2-ccnp/2.33-segmentation/) Segmentation : VRF-Lite, routeur de fusion et pare-feu à zones | [2.12](../tome-2-ccnp/2.12-vrf-lite/), [2.29](../tome-2-ccnp/2.29-acl-urpf-copp/), [2.32](../tome-2-ccnp/2.32-dot1x-mab-ise/) | [3.01](../tome-3-ccie/3.01-asav-nat-politiques/), [3.10](../tome-3-ccie/3.10-fabric-multi-locataire/), [NC.06](../fil-rouge-netcorp/netcorp-06-la-securisation/) |
| [2.34](../tome-2-ccnp/2.34-sans-fil-9800/) Sans-fil avancé : WPA3, itinérance entre contrôleurs, ancre invités et FlexConnect | [1.18](../tome-1-ccna/1.18-sans-fil/), [2.32](../tome-2-ccnp/2.32-dot1x-mab-ise/) | — |
| [2.35](../tome-2-ccnp/2.35-architectures-cloud/) Architectures : conception, SD-Access, SD-WAN et raccordement au cloud | [2.13](../tome-2-ccnp/2.13-bgp-sessions/), [2.14](../tome-2-ccnp/2.14-bgp-attributs/), [2.15](../tome-2-ccnp/2.15-bgp-filtrage/), [2.16](../tome-2-ccnp/2.16-bgp-double-raccordement/), [2.22](../tome-2-ccnp/2.22-ipsec-flexvpn/) | [2.36](../tome-2-ccnp/2.36-lisp-vxlan/), [3.11](../tome-3-ccie/3.11-sdwan-controleurs/) |
| [2.36](../tome-2-ccnp/2.36-lisp-vxlan/) Virtualisation du réseau : LISP et VXLAN | [2.05](../tome-2-ccnp/2.05-ospf-multizone/), [2.35](../tome-2-ccnp/2.35-architectures-cloud/) | — |
| [2.37](../tome-2-ccnp/2.37-python-netmiko/) Python et Netmiko : inventaire, sauvegarde, déploiement et conformité | [0.04](../tome-0-fondations/0.04-linux-reseau/), [1.20](../tome-1-ccna/1.20-automatisation/) | [2.38](../tome-2-ccnp/2.38-netconf-restconf-yang/), [2.39](../tome-2-ccnp/2.39-ansible/), [3.21](../tome-3-ccie/3.21-netbox-source-de-verite/), [3.25](../tome-3-ccie/3.25-netconf-restconf-echelle/), [M.04](../parcours-metier/m04-exploitation-conformite/) |
| [2.38](../tome-2-ccnp/2.38-netconf-restconf-yang/) NETCONF, RESTCONF et YANG | [2.37](../tome-2-ccnp/2.37-python-netmiko/) | [2.40](../tome-2-ccnp/2.40-eem-guestshell-telemetrie/), [3.24](../tome-3-ccie/3.24-telemetrie-gnmi/), [3.25](../tome-3-ccie/3.25-netconf-restconf-echelle/) |
| [2.39](../tome-2-ccnp/2.39-ansible/) Ansible pour le réseau : inventaire, coffre-fort, modules de ressources et idempotence | [1.20](../tome-1-ccna/1.20-automatisation/), [2.37](../tome-2-ccnp/2.37-python-netmiko/) | [3.21](../tome-3-ccie/3.21-netbox-source-de-verite/), [3.22](../tome-3-ccie/3.22-ansible-netbox/) |
| [2.40](../tome-2-ccnp/2.40-eem-guestshell-telemetrie/) Automatisation embarquée : EEM, Guest Shell et télémétrie | [2.11](../tome-2-ccnp/2.11-pbr-ipsla/), [2.38](../tome-2-ccnp/2.38-netconf-restconf-yang/) | — |
| [2.41](../tome-2-ccnp/2.41-tickets-enarsi/) Tickets de dépannage ENARSI | [2.05](../tome-2-ccnp/2.05-ospf-multizone/), [2.06](../tome-2-ccnp/2.06-ospf-zones-speciales/), [2.07](../tome-2-ccnp/2.07-ospf-securite-filtrage/), [2.08](../tome-2-ccnp/2.08-ospfv3-af/), [2.09](../tome-2-ccnp/2.09-eigrp/), [2.10](../tome-2-ccnp/2.10-redistribution/), [2.11](../tome-2-ccnp/2.11-pbr-ipsla/), [2.12](../tome-2-ccnp/2.12-vrf-lite/), [2.13](../tome-2-ccnp/2.13-bgp-sessions/), [2.14](../tome-2-ccnp/2.14-bgp-attributs/), [2.15](../tome-2-ccnp/2.15-bgp-filtrage/), [2.16](../tome-2-ccnp/2.16-bgp-double-raccordement/), [2.17](../tome-2-ccnp/2.17-bgp-rr-ipv6/), [2.18](../tome-2-ccnp/2.18-nat-avancee/), [2.29](../tome-2-ccnp/2.29-acl-urpf-copp/) | — |
| [2.42](../tome-2-ccnp/2.42-examen-blanc-ccnp/) Examen blanc pratique CCNP : la clinique Saint-Éloi | Tome 2 | — |
| [3.01](../tome-3-ccie/3.01-asav-nat-politiques/) ASAv : interfaces, niveaux de sécurité, NAT et politiques | [1.08](../tome-1-ccna/1.08-nat-pat/), [2.29](../tome-2-ccnp/2.29-acl-urpf-copp/), [2.33](../tome-2-ccnp/2.33-segmentation/) | [3.02](../tome-3-ccie/3.02-asav-vpn-ha/), [3.03](../tome-3-ccie/3.03-fortigate-politiques-vpn/), [NC.05](../fil-rouge-netcorp/netcorp-05-les-agences/) |
| [3.02](../tome-3-ccie/3.02-asav-vpn-ha/) ASAv : VPN site à site IKEv2 et haute disponibilité (failover) | [2.22](../tome-2-ccnp/2.22-ipsec-flexvpn/), [3.01](../tome-3-ccie/3.01-asav-nat-politiques/) | [NC.05](../fil-rouge-netcorp/netcorp-05-les-agences/) |
| [3.03](../tome-3-ccie/3.03-fortigate-politiques-vpn/) FortiGate : politiques, NAT, publication et VPN IPsec vers IOS-XE | [2.22](../tome-2-ccnp/2.22-ipsec-flexvpn/), [3.01](../tome-3-ccie/3.01-asav-nat-politiques/) | [3.04](../tome-3-ccie/3.04-fortigate-sdwan-profils/), [3.05](../tome-3-ccie/3.05-interop-ipsec-bgp/) |
| [3.04](../tome-3-ccie/3.04-fortigate-sdwan-profils/) FortiGate : SD-WAN à deux opérateurs et profils de sécurité | [3.03](../tome-3-ccie/3.03-fortigate-politiques-vpn/) | — |
| [3.05](../tome-3-ccie/3.05-interop-ipsec-bgp/) Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS | [2.13](../tome-2-ccnp/2.13-bgp-sessions/), [2.22](../tome-2-ccnp/2.22-ipsec-flexvpn/), [3.03](../tome-3-ccie/3.03-fortigate-politiques-vpn/) | — |
| [3.06](../tome-3-ccie/3.06-nxos-vpc/) NX-OS : prise en main et vPC | [1.04](../tome-1-ccna/1.04-etherchannel/), [1.06](../tome-1-ccna/1.06-ospfv2/), [2.04](../tome-2-ccnp/2.04-campus-fhrp/) | [3.07](../tome-3-ccie/3.07-nxos-ospf-bgp/), [NC.08](../fil-rouge-netcorp/netcorp-08-le-datacenter/) |
| [3.07](../tome-3-ccie/3.07-nxos-ospf-bgp/) NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure | [2.05](../tome-2-ccnp/2.05-ospf-multizone/), [2.13](../tome-2-ccnp/2.13-bgp-sessions/), [3.06](../tome-3-ccie/3.06-nxos-vpc/) | [3.08](../tome-3-ccie/3.08-vxlan-flood-learn/), [NC.08](../fil-rouge-netcorp/netcorp-08-le-datacenter/) |
| [3.08](../tome-3-ccie/3.08-vxlan-flood-learn/) VXLAN en flood and learn : multicast et réplication à la source | [2.25](../tome-2-ccnp/2.25-multicast/), [3.07](../tome-3-ccie/3.07-nxos-ospf-bgp/) | [3.09](../tome-3-ccie/3.09-vxlan-bgp-evpn/), [3.27](../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/), [NC.08](../fil-rouge-netcorp/netcorp-08-le-datacenter/) |
| [3.09](../tome-3-ccie/3.09-vxlan-bgp-evpn/) VXLAN BGP EVPN : routes de type 2, 3 et 5, passerelle anycast | [2.17](../tome-2-ccnp/2.17-bgp-rr-ipv6/), [3.08](../tome-3-ccie/3.08-vxlan-flood-learn/) | [3.10](../tome-3-ccie/3.10-fabric-multi-locataire/), [3.18](../tome-3-ccie/3.18-l2vpn-vpws-evpn/), [3.27](../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/), [NC.08](../fil-rouge-netcorp/netcorp-08-le-datacenter/) |
| [3.10](../tome-3-ccie/3.10-fabric-multi-locataire/) Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure | [2.33](../tome-2-ccnp/2.33-segmentation/), [3.09](../tome-3-ccie/3.09-vxlan-bgp-evpn/) | [3.27](../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/), [NC.08](../fil-rouge-netcorp/netcorp-08-le-datacenter/) |
| [3.11](../tome-3-ccie/3.11-sdwan-controleurs/) SD-WAN Cisco : contrôleurs, autorité de certification et plan de contrôle | [2.22](../tome-2-ccnp/2.22-ipsec-flexvpn/), [2.35](../tome-2-ccnp/2.35-architectures-cloud/) | [3.12](../tome-3-ccie/3.12-sdwan-wan-edges/), [4.14](../tome-4-objectif-ccie/4.14-conception-sdwan/), [NC.09](../fil-rouge-netcorp/netcorp-09-le-wan-operateur/) |
| [3.12](../tome-3-ccie/3.12-sdwan-wan-edges/) SD-WAN Cisco : raccordement des WAN Edges (Catalyst 8000V) | [3.11](../tome-3-ccie/3.11-sdwan-controleurs/) | [3.13](../tome-3-ccie/3.13-sdwan-politiques/), [4.14](../tome-4-objectif-ccie/4.14-conception-sdwan/), [NC.09](../fil-rouge-netcorp/netcorp-09-le-wan-operateur/) |
| [3.13](../tome-3-ccie/3.13-sdwan-politiques/) SD-WAN Cisco : politiques centralisées (contrôle, données, routage applicatif) | [3.12](../tome-3-ccie/3.12-sdwan-wan-edges/) | [3.14](../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/), [4.14](../tome-4-objectif-ccie/4.14-conception-sdwan/), [NC.09](../fil-rouge-netcorp/netcorp-09-le-wan-operateur/) |
| [3.14](../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/) SD-WAN Cisco : groupes de configuration, accès Internet local et QoS | [2.24](../tome-2-ccnp/2.24-qos/), [3.13](../tome-3-ccie/3.13-sdwan-politiques/) | [4.14](../tome-4-objectif-ccie/4.14-conception-sdwan/), [NC.09](../fil-rouge-netcorp/netcorp-09-le-wan-operateur/) |
| [3.15](../tome-3-ccie/3.15-mpls-isis-ldp/) Cœur MPLS de TransitNet : IS-IS et LDP entre IOS XR et IOS-XE | [2.05](../tome-2-ccnp/2.05-ospf-multizone/) | [3.16](../tome-3-ccie/3.16-mpls-l3vpn/), [3.18](../tome-3-ccie/3.18-l2vpn-vpws-evpn/), [3.19](../tome-3-ccie/3.19-segment-routing-ti-lfa/), [3.20](../tome-3-ccie/3.20-bgp-operateur/), [3.27](../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/), [NC.09](../fil-rouge-netcorp/netcorp-09-le-wan-operateur/) |
| [3.16](../tome-3-ccie/3.16-mpls-l3vpn/) MPLS L3VPN : TransitNet ouvre ses services | [2.12](../tome-2-ccnp/2.12-vrf-lite/), [2.15](../tome-2-ccnp/2.15-bgp-filtrage/), [3.15](../tome-3-ccie/3.15-mpls-isis-ldp/) | [3.17](../tome-3-ccie/3.17-l3vpn-avance/), [NC.09](../fil-rouge-netcorp/netcorp-09-le-wan-operateur/) |
| [3.17](../tome-3-ccie/3.17-l3vpn-avance/) L3VPN avancé : hub and spoke, extranet et Internet en VRF | [3.16](../tome-3-ccie/3.16-mpls-l3vpn/) | — |
| [3.18](../tome-3-ccie/3.18-l2vpn-vpws-evpn/) L2VPN : VPWS par LDP et EVPN VPWS entre IOS XR et IOS-XE | [3.09](../tome-3-ccie/3.09-vxlan-bgp-evpn/), [3.15](../tome-3-ccie/3.15-mpls-isis-ldp/) | — |
| [3.19](../tome-3-ccie/3.19-segment-routing-ti-lfa/) Segment Routing et TI-LFA sur le cœur de TransitNet | [3.15](../tome-3-ccie/3.15-mpls-isis-ldp/) | — |
| [3.20](../tome-3-ccie/3.20-bgp-operateur/) BGP opérateur : réflecteurs hiérarchiques, communautés et RPKI | [2.15](../tome-2-ccnp/2.15-bgp-filtrage/), [2.16](../tome-2-ccnp/2.16-bgp-double-raccordement/), [3.15](../tome-3-ccie/3.15-mpls-isis-ldp/) | — |
| [3.21](../tome-3-ccie/3.21-netbox-source-de-verite/) NetBox, source de vérité du réseau | [2.37](../tome-2-ccnp/2.37-python-netmiko/), [2.39](../tome-2-ccnp/2.39-ansible/) | [3.22](../tome-3-ccie/3.22-ansible-netbox/), [3.23](../tome-3-ccie/3.23-ci-reseau/), [3.26](../tome-3-ccie/3.26-supervision-librenms/), [NC.10](../fil-rouge-netcorp/netcorp-10-l-automatisation/), [M.01](../parcours-metier/m01-documenter-un-reseau/) |
| [3.22](../tome-3-ccie/3.22-ansible-netbox/) Ansible piloté par NetBox | [2.39](../tome-2-ccnp/2.39-ansible/), [3.21](../tome-3-ccie/3.21-netbox-source-de-verite/) | [3.23](../tome-3-ccie/3.23-ci-reseau/), [NC.10](../fil-rouge-netcorp/netcorp-10-l-automatisation/) |
| [3.23](../tome-3-ccie/3.23-ci-reseau/) Intégration continue réseau : Git, Batfish et pyATS | [3.21](../tome-3-ccie/3.21-netbox-source-de-verite/), [3.22](../tome-3-ccie/3.22-ansible-netbox/) | [NC.10](../fil-rouge-netcorp/netcorp-10-l-automatisation/) |
| [3.24](../tome-3-ccie/3.24-telemetrie-gnmi/) Télémétrie : gNMI, MDT, Telegraf, InfluxDB et Grafana | [2.38](../tome-2-ccnp/2.38-netconf-restconf-yang/) | [NC.10](../fil-rouge-netcorp/netcorp-10-l-automatisation/) |
| [3.25](../tome-3-ccie/3.25-netconf-restconf-echelle/) Programmabilité à l'échelle : transactions NETCONF et RESTCONF en parallèle | [2.37](../tome-2-ccnp/2.37-python-netmiko/), [2.38](../tome-2-ccnp/2.38-netconf-restconf-yang/) | [NC.10](../fil-rouge-netcorp/netcorp-10-l-automatisation/) |
| [3.26](../tome-3-ccie/3.26-supervision-librenms/) Supervision : LibreNMS, SNMPv3, Syslog et alertes | [2.27](../tome-2-ccnp/2.27-gestion-securisee/), [3.21](../tome-3-ccie/3.21-netbox-source-de-verite/) | [NC.10](../fil-rouge-netcorp/netcorp-10-l-automatisation/) |
| [3.27](../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/) Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main) | [3.08](../tome-3-ccie/3.08-vxlan-flood-learn/), [3.09](../tome-3-ccie/3.09-vxlan-bgp-evpn/), [3.10](../tome-3-ccie/3.10-fabric-multi-locataire/), [3.15](../tome-3-ccie/3.15-mpls-isis-ldp/) | — |
| [4.01](../tome-4-objectif-ccie/4.01-ospf-profondeur/) OSPF en profondeur : NSSA, adresse de transfert, aires isolées et filtrage | [2.05](../tome-2-ccnp/2.05-ospf-multizone/), [2.06](../tome-2-ccnp/2.06-ospf-zones-speciales/), [2.07](../tome-2-ccnp/2.07-ospf-securite-filtrage/), [2.08](../tome-2-ccnp/2.08-ospfv3-af/) | [4.04](../tome-4-objectif-ccie/4.04-redistribution-multipoint/), [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/), [4.13](../tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/), [4.15](../tome-4-objectif-ccie/4.15-depannage-1/), [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) |
| [4.02](../tome-4-objectif-ccie/4.02-eigrp-profondeur/) EIGRP en profondeur : mode nommé, stub et leak-map, variance, résumés et filtrage par étiquette | [2.09](../tome-2-ccnp/2.09-eigrp/) | [4.04](../tome-4-objectif-ccie/4.04-redistribution-multipoint/), [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/), [4.15](../tome-4-objectif-ccie/4.15-depannage-1/), [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) |
| [4.03](../tome-4-objectif-ccie/4.03-bgp-profondeur/) BGP en profondeur : confédération, local-as, communautés et politiques des opérateurs | [2.13](../tome-2-ccnp/2.13-bgp-sessions/), [2.14](../tome-2-ccnp/2.14-bgp-attributs/), [2.15](../tome-2-ccnp/2.15-bgp-filtrage/), [2.16](../tome-2-ccnp/2.16-bgp-double-raccordement/), [2.17](../tome-2-ccnp/2.17-bgp-rr-ipv6/) | [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/), [4.13](../tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/), [4.15](../tome-4-objectif-ccie/4.15-depannage-1/), [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) |
| [4.04](../tome-4-objectif-ccie/4.04-redistribution-multipoint/) Redistribution multipoint : étiquettes, distances administratives et domaines imbriqués | [2.10](../tome-2-ccnp/2.10-redistribution/), [4.01](../tome-4-objectif-ccie/4.01-ospf-profondeur/), [4.02](../tome-4-objectif-ccie/4.02-eigrp-profondeur/) | [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/), [4.12](../tome-4-objectif-ccie/4.12-migration-sans-coupure/), [4.15](../tome-4-objectif-ccie/4.15-depannage-1/), [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) |
| [4.05](../tome-4-objectif-ccie/4.05-multicast-avance/) Multicast avancé : BSR, Auto-RP, SSM, MSDP et MBGP entre deux domaines | [2.25](../tome-2-ccnp/2.25-multicast/) | [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/), [4.15](../tome-4-objectif-ccie/4.15-depannage-1/), [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/), [4.22](../tome-4-objectif-ccie/4.22-multicast-l2-bidir-ipv6/) |
| [4.06](../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/) IPv6 de bout en bout : délégation de préfixe, SLAAC et DHCPv6, sécurité du premier saut, OSPFv3 et tunnel 6in4 | [1.12](../tome-1-ccna/1.12-ipv6/), [2.08](../tome-2-ccnp/2.08-ospfv3-af/), [2.19](../tome-2-ccnp/2.19-ipv6-avance/), [2.30](../tome-2-ccnp/2.30-ipv6-fhs/) | [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/), [4.15](../tome-4-objectif-ccie/4.15-depannage-1/), [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) |
| [4.07](../tome-4-objectif-ccie/4.07-qos-bout-en-bout/) QoS de bout en bout : frontière de confiance, marquage, QoS hiérarchique sur tunnel et mesure par IP SLA | [2.24](../tome-2-ccnp/2.24-qos/) | [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/), [4.15](../tome-4-objectif-ccie/4.15-depannage-1/), [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) |
| [4.08](../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/) DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3 | [2.21](../tome-2-ccnp/2.21-dmvpn/), [2.22](../tome-2-ccnp/2.22-ipsec-flexvpn/), [2.23](../tome-2-ccnp/2.23-depannage-vpn/) | [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/), [4.14](../tome-4-objectif-ccie/4.14-conception-sdwan/), [4.15](../tome-4-objectif-ccie/4.15-depannage-1/), [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) |
| [4.09](../tome-4-objectif-ccie/4.09-commutation-mst-pvst/) Commutation en profondeur : région MST, frontière avec Rapid PVST+, EtherChannel et protections | [2.01](../tome-2-ccnp/2.01-trunks-vtp/), [2.02](../tome-2-ccnp/2.02-mst/), [2.03](../tome-2-ccnp/2.03-protections-stp/) | [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/), [4.15](../tome-4-objectif-ccie/4.15-depannage-1/), [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) |
| [4.10](../tome-4-objectif-ccie/4.10-securite-infrastructure/) Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF | [1.11](../tome-1-ccna/1.11-securite-l2/), [2.27](../tome-2-ccnp/2.27-gestion-securisee/), [2.28](../tome-2-ccnp/2.28-aaa-tacacs-radius/), [2.29](../tome-2-ccnp/2.29-acl-urpf-copp/) | [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/), [4.15](../tome-4-objectif-ccie/4.15-depannage-1/), [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) |
| [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/) Atelier de conception : du besoin à l'architecture (Helios) | [4.01](../tome-4-objectif-ccie/4.01-ospf-profondeur/), [4.02](../tome-4-objectif-ccie/4.02-eigrp-profondeur/), [4.03](../tome-4-objectif-ccie/4.03-bgp-profondeur/), [4.04](../tome-4-objectif-ccie/4.04-redistribution-multipoint/), [4.05](../tome-4-objectif-ccie/4.05-multicast-avance/), [4.06](../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/), [4.07](../tome-4-objectif-ccie/4.07-qos-bout-en-bout/), [4.08](../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/), [4.09](../tome-4-objectif-ccie/4.09-commutation-mst-pvst/), [4.10](../tome-4-objectif-ccie/4.10-securite-infrastructure/), Tome 2, Tome 3 | [4.14](../tome-4-objectif-ccie/4.14-conception-sdwan/), [4.18](../tome-4-objectif-ccie/4.18-examen-blanc-design/), [4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/) |
| [4.12](../tome-4-objectif-ccie/4.12-migration-sans-coupure/) Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite | [2.09](../tome-2-ccnp/2.09-eigrp/), [2.10](../tome-2-ccnp/2.10-redistribution/), [4.04](../tome-4-objectif-ccie/4.04-redistribution-multipoint/) | [4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/) |
| [4.13](../tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/) Haute disponibilité et convergence : HSRP rapide, BFD, LFA et BGP PIC | [2.04](../tome-2-ccnp/2.04-campus-fhrp/), [4.01](../tome-4-objectif-ccie/4.01-ospf-profondeur/), [4.03](../tome-4-objectif-ccie/4.03-bgp-profondeur/) | [4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/) |
| [4.14](../tome-4-objectif-ccie/4.14-conception-sdwan/) Conception SD-WAN : de DMVPN à Catalyst SD-WAN chez Helios | [3.11](../tome-3-ccie/3.11-sdwan-controleurs/), [3.12](../tome-3-ccie/3.12-sdwan-wan-edges/), [3.13](../tome-3-ccie/3.13-sdwan-politiques/), [3.14](../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/), [4.08](../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/), [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/) | [4.18](../tome-4-objectif-ccie/4.18-examen-blanc-design/), [4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/) |
| [4.15](../tome-4-objectif-ccie/4.15-depannage-1/) Session de dépannage 1 (Helios) : campus, OSPF et agences | [4.01](../tome-4-objectif-ccie/4.01-ospf-profondeur/), [4.02](../tome-4-objectif-ccie/4.02-eigrp-profondeur/), [4.03](../tome-4-objectif-ccie/4.03-bgp-profondeur/), [4.04](../tome-4-objectif-ccie/4.04-redistribution-multipoint/), [4.05](../tome-4-objectif-ccie/4.05-multicast-avance/), [4.06](../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/), [4.07](../tome-4-objectif-ccie/4.07-qos-bout-en-bout/), [4.08](../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/), [4.09](../tome-4-objectif-ccie/4.09-commutation-mst-pvst/), [4.10](../tome-4-objectif-ccie/4.10-securite-infrastructure/) | [4.16](../tome-4-objectif-ccie/4.16-depannage-2/), [4.17](../tome-4-objectif-ccie/4.17-depannage-3/), [4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/) |
| [4.16](../tome-4-objectif-ccie/4.16-depannage-2/) Session de dépannage 2 (Helios) : Internet, MPLS et services | [4.15](../tome-4-objectif-ccie/4.15-depannage-1/) | [4.17](../tome-4-objectif-ccie/4.17-depannage-3/), [4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/) |
| [4.17](../tome-4-objectif-ccie/4.17-depannage-3/) Session de dépannage 3 (Helios) : pannes croisées | [4.15](../tome-4-objectif-ccie/4.15-depannage-1/), [4.16](../tome-4-objectif-ccie/4.16-depannage-2/) | [4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/) |
| [4.18](../tome-4-objectif-ccie/4.18-examen-blanc-design/) Examen blanc : module Design (3 h) · le groupe Altis | [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/), [4.14](../tome-4-objectif-ccie/4.14-conception-sdwan/) | [4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/) |
| [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) Examen blanc : Deploy, partie 1 (Helios) : campus, OSPF, DMVPN et EIGRP | [4.01](../tome-4-objectif-ccie/4.01-ospf-profondeur/), [4.02](../tome-4-objectif-ccie/4.02-eigrp-profondeur/), [4.03](../tome-4-objectif-ccie/4.03-bgp-profondeur/), [4.04](../tome-4-objectif-ccie/4.04-redistribution-multipoint/), [4.05](../tome-4-objectif-ccie/4.05-multicast-avance/), [4.06](../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/), [4.07](../tome-4-objectif-ccie/4.07-qos-bout-en-bout/), [4.08](../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/), [4.09](../tome-4-objectif-ccie/4.09-commutation-mst-pvst/), [4.10](../tome-4-objectif-ccie/4.10-securite-infrastructure/) | [4.20](../tome-4-objectif-ccie/4.20-examen-blanc-deploy-2/), [4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/) |
| [4.20](../tome-4-objectif-ccie/4.20-examen-blanc-deploy-2/) Examen blanc : Deploy, partie 2 (Helios) : BGP, MPLS, multicast, IPv6, QoS et services | [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) | [4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/) |
| [4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/) Examen blanc complet (8 h) : Design, Deploy et Operate (Helios) | [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/), [4.12](../tome-4-objectif-ccie/4.12-migration-sans-coupure/), [4.13](../tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/), [4.14](../tome-4-objectif-ccie/4.14-conception-sdwan/), [4.15](../tome-4-objectif-ccie/4.15-depannage-1/), [4.16](../tome-4-objectif-ccie/4.16-depannage-2/), [4.17](../tome-4-objectif-ccie/4.17-depannage-3/), [4.18](../tome-4-objectif-ccie/4.18-examen-blanc-design/), [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/), [4.20](../tome-4-objectif-ccie/4.20-examen-blanc-deploy-2/) | — |
| [4.22](../tome-4-objectif-ccie/4.22-multicast-l2-bidir-ipv6/) Multicast : IGMP snooping et querier, filtres, PIM bidirectionnel, chemins multiples et PIMv6 | [2.08](../tome-2-ccnp/2.08-ospfv3-af/), [2.25](../tome-2-ccnp/2.25-multicast/), [4.05](../tome-4-objectif-ccie/4.05-multicast-avance/) | — |
| [NC.01](../fil-rouge-netcorp/netcorp-01-premier-bureau/) NetCorp 01 : le premier bureau de Lyon | [1.01](../tome-1-ccna/1.01-vlans-trunks/), [1.02](../tome-1-ccna/1.02-inter-vlan/), [1.03](../tome-1-ccna/1.03-rapid-pvst/), [1.04](../tome-1-ccna/1.04-etherchannel/), [1.05](../tome-1-ccna/1.05-adressage-statique/), [1.06](../tome-1-ccna/1.06-ospfv2/), [1.07](../tome-1-ccna/1.07-services-ip/), [1.08](../tome-1-ccna/1.08-nat-pat/) | [NC.02](../fil-rouge-netcorp/netcorp-02-la-croissance/) |
| [NC.02](../fil-rouge-netcorp/netcorp-02-la-croissance/) NetCorp 02 : la croissance | [1.09](../tome-1-ccna/1.09-acl/), [1.10](../tome-1-ccna/1.10-aaa-radius/), [1.11](../tome-1-ccna/1.11-securite-l2/), [1.12](../tome-1-ccna/1.12-ipv6/), [1.13](../tome-1-ccna/1.13-hsrp-vrrp/), [NC.01](../fil-rouge-netcorp/netcorp-01-premier-bureau/) | [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) |
| [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) NetCorp 03 : le siège de Paris | [2.01](../tome-2-ccnp/2.01-trunks-vtp/), [2.02](../tome-2-ccnp/2.02-mst/), [2.03](../tome-2-ccnp/2.03-protections-stp/), [2.04](../tome-2-ccnp/2.04-campus-fhrp/), [2.05](../tome-2-ccnp/2.05-ospf-multizone/), [2.06](../tome-2-ccnp/2.06-ospf-zones-speciales/), [2.07](../tome-2-ccnp/2.07-ospf-securite-filtrage/), [2.08](../tome-2-ccnp/2.08-ospfv3-af/), [2.09](../tome-2-ccnp/2.09-eigrp/), [NC.02](../fil-rouge-netcorp/netcorp-02-la-croissance/) | [NC.04](../fil-rouge-netcorp/netcorp-04-deux-operateurs/) |
| [NC.04](../fil-rouge-netcorp/netcorp-04-deux-operateurs/) NetCorp 04 : deux opérateurs | [2.13](../tome-2-ccnp/2.13-bgp-sessions/), [2.14](../tome-2-ccnp/2.14-bgp-attributs/), [2.15](../tome-2-ccnp/2.15-bgp-filtrage/), [2.16](../tome-2-ccnp/2.16-bgp-double-raccordement/), [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) | [NC.05](../fil-rouge-netcorp/netcorp-05-les-agences/) |
| [NC.05](../fil-rouge-netcorp/netcorp-05-les-agences/) NetCorp 05 : les agences | [2.10](../tome-2-ccnp/2.10-redistribution/), [2.21](../tome-2-ccnp/2.21-dmvpn/), [3.01](../tome-3-ccie/3.01-asav-nat-politiques/), [3.02](../tome-3-ccie/3.02-asav-vpn-ha/), [NC.04](../fil-rouge-netcorp/netcorp-04-deux-operateurs/) | [NC.06](../fil-rouge-netcorp/netcorp-06-la-securisation/) |
| [NC.06](../fil-rouge-netcorp/netcorp-06-la-securisation/) NetCorp 06 : la sécurisation | [2.27](../tome-2-ccnp/2.27-gestion-securisee/), [2.28](../tome-2-ccnp/2.28-aaa-tacacs-radius/), [2.29](../tome-2-ccnp/2.29-acl-urpf-copp/), [2.30](../tome-2-ccnp/2.30-ipv6-fhs/), [2.31](../tome-2-ccnp/2.31-ise-premiers-pas/), [2.32](../tome-2-ccnp/2.32-dot1x-mab-ise/), [2.33](../tome-2-ccnp/2.33-segmentation/), [NC.05](../fil-rouge-netcorp/netcorp-05-les-agences/) | [NC.07](../fil-rouge-netcorp/netcorp-07-le-rachat/) |
| [NC.07](../fil-rouge-netcorp/netcorp-07-le-rachat/) NetCorp 07 : le rachat | [2.10](../tome-2-ccnp/2.10-redistribution/), [2.18](../tome-2-ccnp/2.18-nat-avancee/), [NC.06](../fil-rouge-netcorp/netcorp-06-la-securisation/) | [NC.08](../fil-rouge-netcorp/netcorp-08-le-datacenter/) |
| [NC.08](../fil-rouge-netcorp/netcorp-08-le-datacenter/) NetCorp 08 : le datacenter | [3.06](../tome-3-ccie/3.06-nxos-vpc/), [3.07](../tome-3-ccie/3.07-nxos-ospf-bgp/), [3.08](../tome-3-ccie/3.08-vxlan-flood-learn/), [3.09](../tome-3-ccie/3.09-vxlan-bgp-evpn/), [3.10](../tome-3-ccie/3.10-fabric-multi-locataire/), [NC.07](../fil-rouge-netcorp/netcorp-07-le-rachat/) | [NC.09](../fil-rouge-netcorp/netcorp-09-le-wan-operateur/) |
| [NC.09](../fil-rouge-netcorp/netcorp-09-le-wan-operateur/) NetCorp 09 : le WAN opérateur | [3.11](../tome-3-ccie/3.11-sdwan-controleurs/), [3.12](../tome-3-ccie/3.12-sdwan-wan-edges/), [3.13](../tome-3-ccie/3.13-sdwan-politiques/), [3.14](../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/), [3.15](../tome-3-ccie/3.15-mpls-isis-ldp/), [3.16](../tome-3-ccie/3.16-mpls-l3vpn/), [NC.08](../fil-rouge-netcorp/netcorp-08-le-datacenter/) | [NC.10](../fil-rouge-netcorp/netcorp-10-l-automatisation/) |
| [NC.10](../fil-rouge-netcorp/netcorp-10-l-automatisation/) NetCorp 10 : l'automatisation et l'épreuve finale | [3.21](../tome-3-ccie/3.21-netbox-source-de-verite/), [3.22](../tome-3-ccie/3.22-ansible-netbox/), [3.23](../tome-3-ccie/3.23-ci-reseau/), [3.24](../tome-3-ccie/3.24-telemetrie-gnmi/), [3.25](../tome-3-ccie/3.25-netconf-restconf-echelle/), [3.26](../tome-3-ccie/3.26-supervision-librenms/), [NC.09](../fil-rouge-netcorp/netcorp-09-le-wan-operateur/) | — |
| [M.01](../parcours-metier/m01-documenter-un-reseau/) Documenter un réseau : schémas, plans d'adressage, NetBox | [3.21](../tome-3-ccie/3.21-netbox-source-de-verite/), Tome 1 | [M.02](../parcours-metier/m02-gerer-un-changement/), [M.03](../parcours-metier/m03-methodologie-depannage/), [M.04](../parcours-metier/m04-exploitation-conformite/), [M.05](../parcours-metier/m05-entretien-technique/) |
| [M.02](../parcours-metier/m02-gerer-un-changement/) Gérer un changement : MOP, fenêtre de maintenance, retour arrière | [1.06](../tome-1-ccna/1.06-ospfv2/), [1.08](../tome-1-ccna/1.08-nat-pat/), [2.11](../tome-2-ccnp/2.11-pbr-ipsla/), [M.01](../parcours-metier/m01-documenter-un-reseau/) | [M.03](../parcours-metier/m03-methodologie-depannage/), [M.04](../parcours-metier/m04-exploitation-conformite/), [M.05](../parcours-metier/m05-entretien-technique/) |
| [M.03](../parcours-metier/m03-methodologie-depannage/) Méthodologie de dépannage et gestion des tickets | [1.22](../tome-1-ccna/1.22-depannage-l2/), [1.23](../tome-1-ccna/1.23-tickets-ccna/), [M.01](../parcours-metier/m01-documenter-un-reseau/), [M.02](../parcours-metier/m02-gerer-un-changement/) | [M.04](../parcours-metier/m04-exploitation-conformite/), [M.05](../parcours-metier/m05-entretien-technique/) |
| [M.04](../parcours-metier/m04-exploitation-conformite/) Exploitation et conformité : sauvegardes, audits, durcissement | [1.16](../tome-1-ccna/1.16-supervision/), [2.27](../tome-2-ccnp/2.27-gestion-securisee/), [2.37](../tome-2-ccnp/2.37-python-netmiko/), [M.01](../parcours-metier/m01-documenter-un-reseau/), [M.02](../parcours-metier/m02-gerer-un-changement/), [M.03](../parcours-metier/m03-methodologie-depannage/) | [M.05](../parcours-metier/m05-entretien-technique/) |
| [M.05](../parcours-metier/m05-entretien-technique/) Préparer un entretien technique d'ingénieur réseau | [M.01](../parcours-metier/m01-documenter-un-reseau/), [M.02](../parcours-metier/m02-gerer-un-changement/), [M.03](../parcours-metier/m03-methodologie-depannage/), [M.04](../parcours-metier/m04-exploitation-conformite/) | — |
