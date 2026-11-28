import katex from "katex";
import { defineMdastPlugin } from "satteri";

export function satteriKatex() {
  function render(node, displayMode) {
    const html = katex.renderToString(node.value, {
      displayMode,
      throwOnError: false,
    });
    return { raw: html.replace(/\\/g, "\\\\"), mdxExpressions: false };
  }

  return defineMdastPlugin({
    name: "cactus-katex",
    math: (node) => render(node, true),
    inlineMath: (node) => render(node, false),
  });
}
