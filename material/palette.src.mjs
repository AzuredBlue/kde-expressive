// node palette.mjs '#rrggbb' expressive|tonal-spot|… dark|light  ->  every Material role as JSON
// palette.mjs is this file bundled with Google's library (Apache-2.0, see LICENSE). To rebuild it:
// npm i @material/material-color-utilities@0.4.0 && bun build palette.src.mjs --target=node --outfile=palette.mjs
import {argbFromHex, DynamicScheme, Hct, hexFromArgb, MaterialDynamicColors, Variant} from '@material/material-color-utilities';

const [color, type, mode] = process.argv.slice(2);
const variant = Variant[type.toUpperCase().replaceAll('-', '_')];
if (variant === undefined) throw new Error(`unknown scheme type: ${type}`);
const scheme = new DynamicScheme({
  sourceColorHct: Hct.fromInt(argbFromHex(color)), variant, isDark: mode === 'dark', contrastLevel: 0, specVersion: '2025', platform: 'phone',
});
console.log(JSON.stringify(Object.fromEntries(
    new MaterialDynamicColors().allColors.map(c => [c.name, hexFromArgb(c.getArgb(scheme))]))));
