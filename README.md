# MIB2 PQ EEPROM Brand Changer

Changes the factory brand in a 64 KiB M95512 EEPROM dump. The script checks all three copies of the brand record, updates them, and recalculates CRC-32/MPEG-2 for each copy.

The EEPROM brand byte uses `0x01` for VW, `0x04` for SEAT, and `0x08` for Škoda. It appears at offsets `0x0082`, `0x9982`, and `0xF302`.

## WLAN on SEAT

SEAT MIB2 STD PQ units block WLAN based on the factory brand, even when WLAN is enabled in long coding. The networking log reports `WLAN is not allowed.` Setting the EEPROM brand to VW removes this brand restriction.

## Usage

```sh
python3 mst2_eeprom_brand.py original.bin modified.bin vw
```

Use Python 3 and a complete 65,536-byte dump. Supported brands are `vw` (default), `seat`, and `skoda`. Keep your original dump and use a separate output filename. The script produces `modified.bin` and `modified.hex` for offline use. Programming the modified image requires physical access to the M95512 chip and an SPI EEPROM programmer.
