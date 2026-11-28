import katex from "katex";
import { defineMdastPlugin } from "satteri";

export function satteriKatex() {
  function render(node, displayMode) {
    const html = katex.renderToString(node.value, {
      displayMode,
      throwOnError: false,
    });
    return { type: "html", value: html };
  }

  return defineMdastPlugin({
    name: "cactus-katex",
    math: (node) => render(node, true),
    inlineMath: (node) => render(node, false),
  });
}
