import "@testing-library/jest-dom/vitest";
import { vi } from "vitest";

// Pitfall 3 (03-RESEARCH): jsdom no implementa HTMLMediaElement.play() —
// emite ruido "Not implemented" sin lanzar. El stub cubre SOLO play(); las
// pruebas de velocidad usan playbackRate, que jsdom 31 soporta nativamente
// (superficies distintas — no "arreglar" un lado por el otro).
if (!window.HTMLMediaElement.prototype.play) {
  window.HTMLMediaElement.prototype.play = vi.fn(() => Promise.resolve());
}
