# kwapor 0.1.0

First version. It replaces the 2022 notebooks, kept in `old/`.

## What it does

- Computes the water consumption, yield and water productivity of a crop over
  an area and a season, from WaPOR v3 (100 m, monthly, 2018 onwards). No account
  is needed
- Four crops: alfalfa, cereals, citrus and sugar beet
- `kwapor run`: results on screen, and in an Excel file with the monthly values
  and the crop parameters used
- `kwapor app`: the same in a local web application, with a map of the area and
  four ready-made areas in the Tadla (Morocco). Optional, with the extra `app`

## Changes from the 2022 notebooks

- Yields are no longer multiplied by 2.49: WaPOR already applies its light use
  efficiency
- Crop parameters are published values, cited in `crops.py`

## Known limits

- Citrus: do not use the yield and water productivity. The yield is about half
  of those observed in the Tadla, for a reason not yet known. The results show a
  warning
- Yields were only compared with a few approximate field values. Take them as
  orders of magnitude
- The plots of the ready-made areas were mapped in 2015-2016: another crop may
  have replaced the original one
- Results are averages over the area, without a map of the pixels
- Python 3.15 or later
