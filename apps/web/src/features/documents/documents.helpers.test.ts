import { describe, expect, it } from "vitest";
import {
  checkUpload,
  countByFilter,
  fileExtension,
  fileSize,
  filterDocuments,
  isAnyInProgress,
  matchesQuery,
  parseStatusFilter,
  pasteErrorKey,
  summarizeDocuments,
  toMegabytes,
  uploadErrorKey,
  usedPercent,
} from "./documents.helpers";
import type { DocumentStatus, StatusFilter } from "./documents.types";

const MB = 1024 * 1024;

function doc(file_name: string, status: DocumentStatus, chunk_count = 0) {
  return { file_name, status, chunk_count };
}

const DOCS = [
  doc("Carta primavera.pdf", "ready", 38),
  doc("platos.xlsx", "ready", 64),
  doc("horarios.md", "pending"),
  doc("eventos-privados.pptx", "processing"),
  doc("carta-escaneada.pdf", "error"),
];

describe("summarizeDocuments", () => {
  it("counts the passages of ready documents only, and the ones in error", () => {
    // A document queued again for re-indexing keeps its old chunks meanwhile.
    const requeued = doc("folleto.pdf", "pending", 5);

    expect(summarizeDocuments([...DOCS, requeued])).toEqual({
      passages: 102,
      readyCount: 2,
      errorCount: 1,
    });
  });
});

describe("filterDocuments", () => {
  it.each<[StatusFilter, string[]]>([
    [
      "all",
      [
        "Carta primavera.pdf",
        "platos.xlsx",
        "horarios.md",
        "eventos-privados.pptx",
        "carta-escaneada.pdf",
      ],
    ],
    ["ready", ["Carta primavera.pdf", "platos.xlsx"]],
    ["progress", ["horarios.md", "eventos-privados.pptx"]],
    ["error", ["carta-escaneada.pdf"]],
  ])("keeps the %s documents", (filter, names) => {
    expect(filterDocuments(DOCS, filter, "").map((d) => d.file_name)).toEqual(names);
  });

  it("searches within the status filter", () => {
    const docs = [...DOCS, doc("Menú de vinos.pdf", "ready", 3)];

    expect(filterDocuments(docs, "error", "carta").map((d) => d.file_name)).toEqual([
      "carta-escaneada.pdf",
    ]);
  });
});

describe("countByFilter", () => {
  it("counts the documents of each filter", () => {
    expect(countByFilter(DOCS)).toEqual({ all: 5, ready: 2, progress: 2, error: 1 });
  });
});

describe("matchesQuery", () => {
  it.each([
    ["Carta primavera.pdf", "   ", true],
    ["Carta primavera.pdf", "PRIMA", true],
    ["Menú de vinos.pdf", "menu", true],
    ["Alergenos.docx", "alérgenos", true],
    ["horarios.md", "carta", false],
  ])("%s matches %j: %s", (name, query, expected) => {
    expect(matchesQuery(name, query)).toBe(expected);
  });
});

describe("parseStatusFilter", () => {
  it.each<[string | null, StatusFilter]>([
    ["ready", "ready"],
    ["progress", "progress"],
    ["error", "error"],
    [null, "all"],
    ["", "all"],
    ["deleted", "all"],
  ])("reads %j as %s", (value, expected) => {
    expect(parseStatusFilter(value)).toBe(expected);
  });
});

describe("isAnyInProgress", () => {
  it.each<[DocumentStatus[], boolean]>([
    [["ready", "pending"], true],
    [["processing"], true],
    [["ready", "error"], false],
    [[], false],
  ])("%j: %s", (statuses, expected) => {
    expect(isAnyInProgress(statuses.map((status) => ({ status })))).toBe(expected);
  });
});

describe("fileSize", () => {
  it.each([
    [500, { unit: "kb", value: 1 }],
    [12 * 1024, { unit: "kb", value: 12 }],
    [MB - 1, { unit: "mb", value: 1 }],
    [MB, { unit: "mb", value: 1 }],
    [1.25 * MB, { unit: "mb", value: 1.3 }],
  ])("%d bytes is %j", (bytes, expected) => {
    expect(fileSize(bytes)).toEqual(expected);
  });
});

describe("toMegabytes", () => {
  it.each([
    [0, 0],
    // A few KB still show as used space.
    [12 * 1024, 0.1],
    [3.44 * MB, 3.4],
    [10 * MB, 10],
  ])("%d bytes is %d MB", (bytes, expected) => {
    expect(toMegabytes(bytes)).toBe(expected);
  });
});

describe("usedPercent", () => {
  it.each([
    [0, 100, 0],
    [34, 100, 34],
    [150, 100, 100],
    [5, 0, 0],
  ])("%d of %d is %d%%", (used, limit, expected) => {
    expect(usedPercent(used, limit)).toBe(expected);
  });
});

describe("fileExtension", () => {
  it.each([
    ["Carta.PDF", ".pdf"],
    ["menu.tar.gz", ".gz"],
    ["preguntas", ""],
    [".env", ""],
    ["notas.", ""],
  ])("%s has %j", (name, expected) => {
    expect(fileExtension(name)).toBe(expected);
  });
});

describe("checkUpload", () => {
  it.each([
    ["carta-antigua.doc", 100, "LEGACY_FORMAT"],
    ["logo.png", 100, "UNSUPPORTED_FORMAT"],
    ["sin-extension", 100, "UNSUPPORTED_FORMAT"],
    ["vacio.txt", 0, "EMPTY_FILE"],
    ["catalogo.pdf", 1001, "NO_ROOM"],
    ["catalogo.pdf", 1000, null],
    ["Precios.XLSX", 10, null],
  ])("%s of %d bytes, with 1000 free: %s", (name, size, expected) => {
    expect(checkUpload({ name, size }, 1000)).toBe(expected);
  });
});

describe("uploadErrorKey", () => {
  it.each([
    ["LEGACY_FORMAT", ".xls", "legacyFormat"],
    // The API names old Office files UNSUPPORTED_FORMAT too.
    ["UNSUPPORTED_FORMAT", ".ppt", "legacyFormat"],
    ["UNSUPPORTED_FORMAT", ".png", "unsupportedFormat"],
    ["CONTENT_MISMATCH", ".pdf", "contentMismatch"],
    ["FILE_UNREADABLE", ".docx", "fileUnreadable"],
    ["EMPTY_FILE", ".txt", "emptyFile"],
    ["INVALID_FILE_NAME", "", "invalidName"],
    ["NO_ROOM", ".pdf", "noRoom"],
    ["STORAGE_LIMIT_REACHED", ".pdf", "noRoom"],
    ["REQUEST_TOO_LARGE", ".pdf", "noRoom"],
    ["UNAUTHORIZED", ".pdf", "signedOut"],
    // No answer reached the browser: the only case that blames the connection.
    ["NETWORK_ERROR", ".pdf", "network"],
    // The API answered with an error of its own: on Askit's side.
    ["INTERNAL_ERROR", ".pdf", "failed"],
    ["HTTP_ERROR", ".pdf", "failed"],
  ])("%s for %j shows %s", (code, extension, expected) => {
    expect(uploadErrorKey(code, extension)).toBe(expected);
  });
});

describe("pasteErrorKey", () => {
  it.each([
    ["STORAGE_LIMIT_REACHED", "noRoom"],
    ["REQUEST_TOO_LARGE", "noRoom"],
    ["UNAUTHORIZED", "signedOut"],
    // The web's server calls the API, so the owner's connection isn't the cause.
    ["NETWORK_ERROR", "failed"],
    ["INTERNAL_ERROR", "failed"],
    ["VALIDATION_ERROR", "failed"],
  ])("%s shows %s", (code, expected) => {
    expect(pasteErrorKey(code)).toBe(expected);
  });
});
