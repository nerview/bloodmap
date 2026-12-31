/* Bridge between Blood and tree-sitter: parses one source buffer and flattens the
 * syntax tree into a preorder array, so Blood makes one copy call instead of one
 * call per node. */
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <tree_sitter/api.h>

const TSLanguage *tree_sitter_javascript(void);
const TSLanguage *tree_sitter_typescript(void);
const TSLanguage *tree_sitter_tsx(void);
const TSLanguage *tree_sitter_python(void);
const TSLanguage *tree_sitter_go(void);
const TSLanguage *tree_sitter_rust(void);

/* The numbers match `Lang` in syntax.blood. */
static const TSLanguage *language(uint32_t lang) {
  switch (lang) {
    case 0: return tree_sitter_javascript();
    case 1: return tree_sitter_typescript();
    case 2: return tree_sitter_tsx();
    case 3: return tree_sitter_python();
    case 4: return tree_sitter_go();
    case 5: return tree_sitter_rust();
    default: return NULL;
  }
}

#define NO_PARENT UINT32_MAX

typedef struct {
  uint32_t kind, field, start, end, row, parent;
} CgNode;

typedef struct {
  CgNode *items;
  size_t len, cap;
  uint32_t errors;
} CgTree;

static int push(CgTree *t, TSTreeCursor *c, uint32_t parent) {
  if (t->len == NO_PARENT) return 0;
  if (t->len == t->cap) {
    size_t cap = t->cap ? t->cap * 2 : 4096;
    CgNode *items = realloc(t->items, cap * sizeof *items);
    if (!items) return 0;
    t->items = items;
    t->cap = cap;
  }
  TSNode n = ts_tree_cursor_current_node(c);
  if (ts_node_is_error(n) || ts_node_is_missing(n)) t->errors++;
  t->items[t->len++] = (CgNode){ts_node_symbol(n), ts_tree_cursor_current_field_id(c),
                                ts_node_start_byte(n), ts_node_end_byte(n),
                                ts_node_start_point(n).row, parent};
  return 1;
}

static int flatten(CgTree *t, TSNode root) {
  TSTreeCursor c = ts_tree_cursor_new(root);
  uint32_t cur = 0;
  int ok = push(t, &c, NO_PARENT);
  while (ok) {
    if (ts_tree_cursor_goto_first_child(&c)) {
      uint32_t parent = cur;
      cur = (uint32_t)t->len;
      ok = push(t, &c, parent);
      continue;
    }
    while (!ts_tree_cursor_goto_next_sibling(&c)) {
      if (!ts_tree_cursor_goto_parent(&c)) goto done;
      cur = t->items[cur].parent;
    }
    uint32_t parent = t->items[cur].parent;
    cur = (uint32_t)t->len;
    ok = push(t, &c, parent);
  }
done:
  ts_tree_cursor_delete(&c);
  return ok;
}

/* Returns NULL on failure (input over 4 GiB, out of memory, or ABI mismatch). */
CgTree *cg_parse(uint32_t lang, const uint8_t *src, size_t len) {
  if (len > UINT32_MAX) return NULL;
  CgTree *t = calloc(1, sizeof *t);
  TSParser *p = ts_parser_new();
  TSTree *tree = NULL;
  int ok = 0;
  if (t && p && ts_parser_set_language(p, language(lang)))
    tree = ts_parser_parse_string(p, NULL, (const char *)src, (uint32_t)len);
  if (tree) {
    ok = flatten(t, ts_tree_root_node(tree));
    ts_tree_delete(tree);
  }
  if (p) ts_parser_delete(p);
  if (!ok && t) {
    free(t->items);
    free(t);
    t = NULL;
  }
  return t;
}

uint64_t cg_len(const CgTree *t) { return t->len; }
uint32_t cg_errors(const CgTree *t) { return t->errors; }

void cg_copy(const CgTree *t, CgNode *out, size_t cap) {
  size_t n = cap < t->len ? cap : t->len;
  for (size_t i = 0; i < n; i++) out[i] = t->items[i];
}

void cg_free(CgTree *t) {
  free(t->items);
  free(t);
}

/* 0 means the grammar has no such name. */
uint32_t cg_kind(uint32_t lang, const uint8_t *name, size_t len) {
  return ts_language_symbol_for_name(language(lang), (const char *)name, (uint32_t)len, true);
}
uint32_t cg_field(uint32_t lang, const uint8_t *name, size_t len) {
  return ts_language_field_id_for_name(language(lang), (const char *)name, (uint32_t)len);
}
