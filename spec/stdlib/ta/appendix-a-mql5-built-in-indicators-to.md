# Module `ta`: technical indicators: Appendix A: MQL5 built-in indicators to Glot

Part of [ta.md](../ta.md) (index, conventions and contents).

## Appendix A. MQL5 built-in indicators to Glot

This table is the input for `compat.mql5` (`compatibility.md`). "Buffer" is the output-line index of the MQL5 indicator. Every converted function passes `style = mt5` when the function has that parameter. Applied price converts per §0.2. When an MQL5 call omits a parameter, `compat.mql5` uses the MT5 default, not the native Glot default (for example `iStochastic` 5, 3, 3 and `iCCI` 14; decision 1.16).

| MQL5 | Glot | Output line |
| --- | --- | --- |
| `iMA(..., ma_method, applied)` | `ta.ma(src, len, method, style = mt5)` | `ma_shift` becomes `x[shift]` |
| `iRSI(period, applied)` | `ta.rsi(src, len, style = mt5)` | |
| `iMACD(fast, slow, signal, applied)` | `ta.macd(src, fast, slow, signal, style = mt5)` | buffer 0 → `.line`, 1 → `.signal` |
| `iOsMA(fast, slow, signal, applied)` | `ta.osma(src, fast, slow, signal)` | |
| `iStochastic(K, D, slowing, ma_method, price_field)` | `ta.stochastic(K, slowing, D, ma_method, price_field, style = mt5)` | buffer 0 → `.k`, 1 → `.d` |
| `iBands(period, shift, deviation, applied)` | `ta.bb(src, period, deviation, sma)` | 0 → `.basis`, 1 → `.upper`, 2 → `.lower` |
| `iATR(period)` | `ta.atr(period, style = mt5)` | |
| `iADX(period)` | `ta.dmi(period, period, style = mt5)` | 0 → `.adx`, 1 → `.plus`, 2 → `.minus` |
| `iADXWilder(period)` | `ta.dmi(period, period, style = pine)` | as above |
| `iCCI(period, applied)` | `ta.cci(src, period)` | |
| `iMomentum(period, applied)` | `ta.roc(src, period) + 100` | |
| `iWPR(period)` | `ta.wpr(period)` | |
| `iSAR(step, maximum)` | `ta.sar(step, step, maximum)` | |
| `iIchimoku(tenkan, kijun, senkou)` | `ta.ichimoku(tenkan, kijun, senkou, displacement = kijun, style = mt5)` | 0 → `.tenkan`, 1 → `.kijun`, 2 → `.cloud_a`, 3 → `.cloud_b`, 4 → chikou (`close[kijun]` read backward) |
| `iEnvelopes(period, shift, ma_method, applied, deviation)` | `ta.envelopes(src, period, deviation%, ma_method, style = mt5)` | 0 → `.upper`, 1 → `.lower` |
| `iAlligator(jaw, jaw_shift, teeth, teeth_shift, lips, lips_shift, ma_method, applied)` | `ta.alligator(src, jaw, jaw_shift, teeth, teeth_shift, lips, lips_shift)` | 0 → `.jaw`, 1 → `.teeth`, 2 → `.lips` (only when `ma_method = SMMA`, the default) |
| `iGator(...)` | `ta.gator(...)` | 0 → `.upper`, 2 → `.lower` |
| `iAO()` | `ta.ao()` | |
| `iAC()` | `ta.ac()` | |
| `iBearsPower(period)` | `ta.bears(period, style = mt5)` | |
| `iBullsPower(period)` | `ta.bulls(period, style = mt5)` | |
| `iDeMarker(period)` | `ta.demarker(period)` | |
| `iForce(period, ma_method, volume)` | `ta.force(period, ma_method, style = mt5)` | |
| `iFractals()` | `ta.fractals(2, 2)` | 0 → `.up`, 1 → `.down`; see the lag note |
| `iMFI(period, volume)` | `ta.mfi(hlc3, period)` | |
| `iOBV(volume)` | `ta.obv(style = mt5)` | |
| `iRVI(period)` | `ta.rvi(period)` | 0 → `.main`, 1 → `.signal` |
| `iStdDev(period, shift, ma_method, applied)` | `ta.stdev_ma(src, period, ma_method, style = mt5)` | |
| `iTEMA(period, shift, applied)` | `ta.tema(src, period, style = mt5)` | |
| `iDEMA(period, shift, applied)` | `ta.dema(src, period, style = mt5)` | |
| `iFrAMA(period, shift, applied)` | `ta.frama(src, period)` | odd `period` not supported |
| `iVIDyA(cmo_period, ema_period, shift, applied)` | `ta.vidya(src, cmo_period, ema_period)` | |
| `iAMA(ama_period, fast, slow, shift, applied)` | `ta.kama(src, ama_period, fast, slow)` | |
| `iTriX(period, applied)` | `ta.trix(src, period, style = mt5)` | |
| `iVolumes(applied_volume)` | `ta.volumes()` | 0 → `.value` |
| `iChaikin(fast, slow, ma_method, volume)` | `ta.chaikin(fast, slow, ma_method, style = mt5)` | |
| `iBWMFI(volume)` | `ta.bwmfi()` | |
| `iAD(volume)` | `ta.accdist()` | |
| `iHighest(count)`, `iLowest(count)` | `ta.highestbars(count)`, `ta.lowestbars(count)` (converted to bar index) | |
