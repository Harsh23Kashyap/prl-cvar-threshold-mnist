# Third-party notices

`src/prl.py` follows advbench (https://github.com/arobey1/advbench at bd2071d3ddf36775100819a99137a042da9e7d8e) for the MNISTNet layers, the uniform perturbation sampler, the SGD settings and the released CVaR threshold rule. advbench is under the MIT license, reproduced here:

```
MIT License

Copyright (c) 2021 Alex Robey

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.```

## Site design review

The website's design direction and screenshot review (`website/UI-SPEC.md`, `website/UNSLOP_REVIEW.md`) follow the method and the list of signs in Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), `skills/unslop/SKILL.md` and `skills/unslop/references/signs.md` at commit 620163e, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No Unslop text or code is copied into the site; the review applies its checklist.

The site uses fonts installed with macOS (Avenir Next Condensed, Hoefler Text, Monaco) by name only; no font files are bundled. The site's build tools (Vite, TypeScript) are development dependencies under their own licenses and are not shipped in `website/dist/`.

## Dependencies

No third-party code or data is copied into this package. The Python dependencies (torch 2.15.0, torchvision 0.29.2, numpy 2.4.6, pytest 9.2.0 and the rest of `environment/uv.lock`) and the site's build tools (Vite 7.3.8, MIT; TypeScript 5.9.3, Apache-2.0) are installed from their lock files under their own licenses, listed in `DATA_AND_LICENSES.md`. MNIST is read from outside the package; its license was not verified.
