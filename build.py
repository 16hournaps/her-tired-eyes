#!/usr/bin/env python3
"""Build her-tired-eyes.

    python3 build.py            # generate themes/*.json from palettes/
    python3 build.py --package  # ...and pack dist/her-tired-eyes-<version>.vsix
    python3 build.py --install  # ...and install it into Code - OSS (then: Developer: Reload Window)

Each palette in palettes/ has `ui` colors (backgrounds, text, accents, git,
terminal) and `syntax` roles. Every variant goes through the same layout
below, so light and dark color exactly the same things.
No dependencies beyond the Python standard library.
"""
import json
import pathlib
import subprocess
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent
PKG = json.loads((ROOT / "package.json").read_text())

TRANSPARENT = "#00000000"


def ui_colors(u, s):
    """Workbench colors. The editor sits on `bg`; side bar, panel and tab strip on
    `bgChrome`; popups on `bgWidget`. Both default to `bg` (one flat background,
    as in the light variant). Accents are the syntax blue/marigold."""
    bg, sunk, fg, dim, faint, border = u["bg"], u["bgSunken"], u["fg"], u["fgDim"], u["fgFaint"], u["border"]
    chrome, widget = u.get("bgChrome", bg), u.get("bgWidget", bg)
    acc = u["accent"]
    c = {
        # base
        "foreground": fg,
        "descriptionForeground": dim,
        "disabledForeground": faint,
        "errorForeground": u["error"],
        "focusBorder": acc + "80",
        "contrastBorder": TRANSPARENT,
        "selection.background": u["selection"],
        "widget.shadow": u["shadow"],
        "widget.border": border,
        "icon.foreground": dim,
        "textLink.foreground": acc,
        "textLink.activeForeground": acc,
        "textPreformat.foreground": s["type"],
        "textBlockQuote.background": sunk,
        "textBlockQuote.border": border,
        "textCodeBlock.background": sunk,
        "sash.hoverBorder": acc + "80",
        "progressBar.background": acc,

        # editor
        "editor.background": bg,
        "editor.foreground": s["code"],
        "editor.lineHighlightBackground": u["lineHighlight"],
        "editor.lineHighlightBorder": TRANSPARENT,
        "editor.selectionBackground": u["selection"],
        "editor.inactiveSelectionBackground": u["selectionInactive"],
        "editor.selectionHighlightBackground": u["wordHighlight"],
        "editor.wordHighlightBackground": u["wordHighlight"],
        "editor.wordHighlightStrongBackground": u["wordHighlight"],
        "editor.findMatchBackground": u["find"] + "40",
        "editor.findMatchBorder": u["find"],
        "editor.findMatchHighlightBackground": u["find"] + "26",
        "editor.findRangeHighlightBackground": u["wordHighlight"],
        "editor.rangeHighlightBackground": u["wordHighlight"],
        "editor.hoverHighlightBackground": u["wordHighlight"],
        "editorCursor.foreground": acc,
        "editorLineNumber.foreground": faint,
        "editorLineNumber.activeForeground": dim,
        "editorIndentGuide.background1": border,
        "editorIndentGuide.activeBackground1": faint,
        "editorWhitespace.foreground": faint + "80",
        "editorRuler.foreground": border,
        "editorCodeLens.foreground": dim,
        "editorInlayHint.foreground": dim,
        "editorInlayHint.background": TRANSPARENT,
        "editorLink.activeForeground": acc,
        "editorBracketMatch.background": u["wordHighlight"],
        "editorBracketMatch.border": s["punct"] + "80",
        "editorError.foreground": u["error"],
        "editorWarning.foreground": u["warning"],
        "editorInfo.foreground": u["info"],
        "editorHint.foreground": dim,
        "editorUnnecessaryCode.opacity": "#00000080",
        "editorGutter.background": bg,
        "editorGutter.addedBackground": u["added"],
        "editorGutter.modifiedBackground": u["modified"],
        "editorGutter.deletedBackground": u["removed"],
        "editorOverviewRuler.border": TRANSPARENT,
        "editorOverviewRuler.addedForeground": u["added"] + "99",
        "editorOverviewRuler.modifiedForeground": u["modified"] + "99",
        "editorOverviewRuler.deletedForeground": u["removed"] + "99",
        "editorOverviewRuler.errorForeground": u["error"],
        "editorOverviewRuler.warningForeground": u["warning"],
        "editorOverviewRuler.findMatchForeground": u["find"],
        "editorStickyScroll.background": bg,
        "editorStickyScrollHover.background": sunk,

        # brackets: VS Code colors nested brackets blue/green/brown by default; dim them like punctuation
        **{f"editorBracketHighlight.foreground{i}": s["punct"] for i in range(1, 7)},
        "editorBracketHighlight.unexpectedBracket.foreground": u["error"],

        # widgets
        "editorWidget.background": widget,
        "editorWidget.border": border,
        "editorWidget.foreground": fg,
        "editorHoverWidget.background": widget,
        "editorHoverWidget.border": border,
        "editorSuggestWidget.background": widget,
        "editorSuggestWidget.border": border,
        "editorSuggestWidget.foreground": fg,
        "editorSuggestWidget.selectedBackground": u["selectionInactive"],
        "editorSuggestWidget.highlightForeground": acc,
        "editorSuggestWidget.focusHighlightForeground": acc,
        "editorMarkerNavigation.background": widget,
        "peekView.border": border,
        "peekViewTitle.background": widget,
        "peekViewTitleLabel.foreground": fg,
        "peekViewTitleDescription.foreground": dim,
        "peekViewEditor.background": bg,
        "peekViewEditor.matchHighlightBackground": u["find"] + "33",
        "peekViewResult.background": widget,
        "peekViewResult.fileForeground": fg,
        "peekViewResult.lineForeground": dim,
        "peekViewResult.selectionBackground": u["selectionInactive"],
        "peekViewResult.matchHighlightBackground": u["find"] + "33",
        "debugExceptionWidget.background": widget,
        "debugExceptionWidget.border": u["error"],
        "debugToolBar.background": widget,

        # diff
        "diffEditor.insertedTextBackground": u["added"] + "24",
        "diffEditor.removedTextBackground": u["removed"] + "1f",
        "diffEditor.insertedLineBackground": u["added"] + "12",
        "diffEditor.removedLineBackground": u["removed"] + "10",
        "diffEditor.diagonalFill": border,

        # lists and trees
        "list.activeSelectionBackground": u["selectionInactive"],
        "list.activeSelectionForeground": fg,
        "list.inactiveSelectionBackground": u["wordHighlight"],
        "list.inactiveSelectionForeground": fg,
        "list.hoverBackground": u["wordHighlight"],
        "list.hoverForeground": fg,
        "list.focusBackground": u["selectionInactive"],
        "list.focusForeground": fg,
        "list.focusOutline": TRANSPARENT,
        "list.focusAndSelectionOutline": TRANSPARENT,
        "list.highlightForeground": acc,
        "list.errorForeground": u["error"],
        "list.warningForeground": u["warning"],
        "list.invalidItemForeground": faint,
        "list.filterMatchBackground": u["find"] + "26",
        "listFilterWidget.background": widget,
        "listFilterWidget.outline": acc,
        "listFilterWidget.noMatchesOutline": u["error"],
        "tree.indentGuidesStroke": border,

        # inputs and buttons
        "input.background": sunk,
        "input.border": TRANSPARENT,
        "input.foreground": fg,
        "input.placeholderForeground": faint,
        "inputOption.activeBorder": acc,
        "inputOption.activeBackground": u["selectionInactive"],
        "inputValidation.errorBackground": bg,
        "inputValidation.errorBorder": u["error"],
        "inputValidation.warningBackground": bg,
        "inputValidation.warningBorder": u["warning"],
        "inputValidation.infoBackground": bg,
        "inputValidation.infoBorder": u["info"],
        "dropdown.background": widget,
        "dropdown.border": border,
        "dropdown.foreground": fg,
        "button.background": acc,
        "button.foreground": u["accentFg"],
        "button.hoverBackground": acc + "e6",
        "button.secondaryBackground": sunk,
        "button.secondaryForeground": fg,
        "checkbox.background": sunk,
        "checkbox.border": border,
        "badge.background": acc + "26",
        "badge.foreground": acc,
        "scrollbar.shadow": TRANSPARENT,
        "scrollbarSlider.background": faint + "40",
        "scrollbarSlider.hoverBackground": faint + "80",
        "scrollbarSlider.activeBackground": faint + "b3",

        # workbench parts, all on the same background
        "activityBar.background": bg,
        "activityBar.border": border,
        "activityBar.foreground": fg,
        "activityBar.inactiveForeground": faint,
        "activityBar.activeBorder": acc,
        "activityBarBadge.background": acc,
        "activityBarBadge.foreground": u["accentFg"],
        "sideBar.background": chrome,
        "sideBar.border": border,
        "sideBar.foreground": dim,
        "sideBarTitle.foreground": dim,
        "sideBarSectionHeader.background": chrome,
        "sideBarSectionHeader.border": TRANSPARENT,
        "sideBarSectionHeader.foreground": dim,
        "editorGroup.border": border,
        "editorGroupHeader.tabsBackground": chrome,
        "editorGroupHeader.tabsBorder": TRANSPARENT,
        "editorGroupHeader.noTabsBackground": bg,
        "tab.activeBackground": bg,
        "tab.activeForeground": fg,
        "tab.activeBorder": acc,
        "tab.inactiveBackground": chrome,
        "tab.inactiveForeground": faint,
        "tab.border": TRANSPARENT,
        "tab.hoverBackground": chrome,
        "tab.hoverForeground": dim,
        "tab.unfocusedActiveForeground": dim,
        "tab.unfocusedActiveBorder": faint,
        "tab.unfocusedInactiveForeground": faint,
        "tab.lastPinnedBorder": border,
        "breadcrumb.foreground": faint,
        "breadcrumb.focusForeground": dim,
        "breadcrumb.activeSelectionForeground": fg,
        "panel.background": chrome,
        "panel.border": border,
        "panelTitle.activeForeground": fg,
        "panelTitle.activeBorder": acc,
        "panelTitle.inactiveForeground": faint,
        "panelSectionHeader.background": chrome,
        "statusBar.background": bg,
        "statusBar.border": border,
        "statusBar.foreground": dim,
        "statusBar.noFolderBackground": bg,
        "statusBar.debuggingBackground": u["warning"],
        "statusBar.debuggingForeground": u["accentFg"],
        "statusBarItem.hoverBackground": u["wordHighlight"],
        "statusBarItem.activeBackground": u["selectionInactive"],
        "statusBarItem.remoteBackground": bg,
        "statusBarItem.remoteForeground": dim,
        "statusBarItem.errorBackground": bg,
        "statusBarItem.errorForeground": u["error"],
        "statusBarItem.warningBackground": bg,
        "statusBarItem.warningForeground": u["warning"],
        "titleBar.activeBackground": bg,
        "titleBar.activeForeground": dim,
        "titleBar.inactiveBackground": bg,
        "titleBar.inactiveForeground": faint,
        "titleBar.border": border,
        "menu.background": widget,
        "menu.foreground": fg,
        "menu.selectionBackground": u["selectionInactive"],
        "menu.selectionForeground": fg,
        "menu.separatorBackground": border,
        "menu.border": border,
        "quickInput.background": widget,
        "quickInput.foreground": fg,
        "quickInputList.focusBackground": u["selectionInactive"],
        "quickInputList.focusForeground": fg,
        "quickInputTitle.background": widget,
        "pickerGroup.foreground": faint,
        "pickerGroup.border": border,
        "keybindingLabel.background": sunk,
        "keybindingLabel.foreground": fg,
        "keybindingLabel.border": border,
        "keybindingLabel.bottomBorder": border,
        "notifications.background": widget,
        "notifications.foreground": fg,
        "notifications.border": border,
        "notificationCenterHeader.background": widget,
        "notificationToast.border": border,
        "notificationsErrorIcon.foreground": u["error"],
        "notificationsWarningIcon.foreground": u["warning"],
        "notificationsInfoIcon.foreground": u["info"],
        "settings.headerForeground": fg,
        "settings.modifiedItemIndicator": acc,
        "welcomePage.background": bg,
        "walkThrough.embeddedEditorBackground": sunk,
        "extensionButton.prominentBackground": acc,
        "extensionButton.prominentForeground": u["accentFg"],
        "extensionButton.prominentHoverBackground": acc + "e6",

        # git
        "gitDecoration.addedResourceForeground": u["added"],
        "gitDecoration.untrackedResourceForeground": u["added"],
        "gitDecoration.modifiedResourceForeground": u["modified"],
        "gitDecoration.deletedResourceForeground": u["removed"],
        "gitDecoration.renamedResourceForeground": u["modified"],
        "gitDecoration.conflictingResourceForeground": u["error"],
        "gitDecoration.ignoredResourceForeground": faint,
        "gitDecoration.submoduleResourceForeground": dim,

        # terminal
        "terminal.background": chrome,
        "terminal.foreground": s["code"],
        "terminalCursor.foreground": acc,
        "terminal.selectionBackground": u["selection"],
        **{"terminal.ansi" + k[0].upper() + k[1:]: v for k, v in u["terminal"].items()},
    }
    return c


def error_tag(s):
    """Error names, defined (`error{ A, B }`) or used (`error.A`, `Set.A`).
    Optional role "errorTag", defaults to flow."""
    return s.get("errorTag", s["flow"])


def semantic_rules(s, bold_functions=True):
    """Rules for semantic tokens (ZLS for Zig). Types deliberately have no rule:
    ZLS labels `KeyHashMap(u8)` (a call) like `u8`, so types come from the grammar.
    `bold_functions` (palette key "boldFunctions", default true) bolds declarations."""
    bold = {"foreground": s["flow"], "bold": True} if bold_functions else s["flow"]
    return {
        "function": s["flow"],
        "method": s["flow"],
        "function.declaration": bold,
        "method.declaration": bold,
        "type.generic": bold,          # pub fn KeyHashMap(...) type
        "errorTag": error_tag(s),      # error{ A, B } and error.A / Set.A
        "enumMember": s.get("enumMember", s["type"]),   # enum { a }, E.a, .a; optional role, defaults to type
        "keywordLiteral": s["type"],   # true false null undefined
    }


def rule(scope, color=None, **extra):
    settings = {"foreground": color} if color else {}
    settings.update(extra)
    return {"scope": scope, "settings": settings}


def general_rules(s):
    """Rules for every language. Careful: semantic tokens without their own rule
    fall back to these, so nothing here may be a prefix of entity.name.type(.struct|
    .enum|.parameter), entity.name.namespace, entity.name.label or variable.* — that
    would recolor ZLS's types, namespaces and member chains in Zig. Bare support.type
    is out for the same reason (VS Code probes it for semantic `type` too)."""
    return [
        rule(["comment", "punctuation.definition.comment"], s["comment"], fontStyle="italic"),
        rule(["comment.block.documentation", "comment.line.documentation",
              "comment.block.documentation punctuation.definition.comment"], s["doc"], fontStyle="italic"),
        rule(["string", "constant.numeric", "constant.language", "constant.character",
              "constant.other", "constant.regexp", "support.constant"], s["type"]),
        rule(["keyword", "storage.type", "storage.modifier", "keyword.control.import",
              "keyword.control.from", "keyword.control.export", "keyword.control.as"], s["keyword"]),
        rule(["keyword.control.conditional", "keyword.control.loop", "keyword.control.flow",
              "keyword.control.return", "keyword.control.trycatch", "keyword.control.exception",
              "keyword.control.switch", "keyword.control.repeat"], s["flow"]),
        rule(["keyword.operator", "punctuation", "meta.brace"], s["punct"]),
        rule(["string punctuation.definition.string"], s["punct"]),
        rule(["entity.name.function", "support.function", "meta.function-call entity.name.function"], s["flow"]),
        rule(["entity.name.type.class", "entity.name.type.interface", "entity.name.type.alias",
              # not bare support.type: VS Code's fallback for a semantic `type` probes it too
              "entity.name.class", "entity.other.inherited-class", "support.type.builtin",
              "support.type.primitive", "support.class", "storage.type.primitive", "entity.name.type.ts", "entity.name.type.tsx",
              "entity.name.type.js", "entity.name.type.rust", "entity.name.type.go",
              "entity.name.type.c", "entity.name.type.cpp", "entity.name.type.java",
              "entity.name.type.cs", "entity.name.type.python"], s["type"]),
        rule(["support.type.property-name", "entity.name.tag", "meta.object-literal.key"], s["keyword"]),
        rule(["entity.other.attribute-name"], s["type"]),
        rule(["invalid", "invalid.illegal"], s["flow"]),
        rule(["invalid.deprecated"], fontStyle="strikethrough"),
        # markup
        rule(["markup.heading", "markup.heading entity.name"], s["keyword"], fontStyle="bold"),
        rule(["markup.bold"], fontStyle="bold"),
        rule(["markup.italic"], fontStyle="italic"),
        rule(["markup.strikethrough"], fontStyle="strikethrough"),
        rule(["markup.inline.raw", "markup.fenced_code", "markup.raw"], s["type"]),
        rule(["markup.underline.link", "string.other.link"], s["keyword"]),
        rule(["markup.quote"], s["doc"], fontStyle="italic"),
        rule(["markup.list punctuation.definition.list"], s["punct"]),
    ]


def zig_rules(s):
    """Zig, on top of the general rules. Scopes like entity.name.type.zig and
    variable.other.member.last come from syntaxes/zig.injection.json."""
    return [
        rule(["source.zig keyword", "source.zig storage.type.function"], s["keyword"]),
        rule([
            "source.zig keyword.control.conditional",
            "source.zig keyword.control.repeat",
            "source.zig keyword.control.async",
            "source.zig keyword.control.trycatch",
            "source.zig keyword.control.flow",   # return break continue defer errdefer, unreachable, @panic
        ], s["flow"]),
        rule("source.zig entity.name.error", error_tag(s)),   # error{ A, B }, error.A
        # the `error` keyword in error.A / error{...}; optional role "errorKeyword", defaults to type
        rule("source.zig keyword.type.error", s.get("errorKeyword", s["type"])),
        rule("source.zig entity.name.function", s["flow"]),
        # @as @bitCast @import @This ...; optional role "builtin", defaults to flow. @panic is
        # keyword.control.flow (grammar injection) and stays flow. No semantic `builtin` rule,
        # so the grammar decides even if ZLS sends builtin tokens.
        rule("source.zig support.function.builtin", s.get("builtin", s["flow"])),
        rule([
            "source.zig entity.name.type",       # PascalCase; `Name(` stays a call
            "source.zig keyword.type",
            "source.zig keyword.structure",
        ], s["type"]),
        # the name in `const Foo = struct {...}`; optional role "typeDecl", defaults to type
        rule("source.zig entity.name.type.declaration", s.get("typeDecl", s["type"])),
        rule(["source.zig string", "source.zig constant"], s["type"]),
        rule(["source.zig keyword.operator", "source.zig punctuation"], s["punct"]),
        rule("source.zig variable.other.member.last", s["chainLast"]),   # last link of a.b.c
        rule(["source.zig comment", "source.zig comment punctuation"], s["comment"]),
        rule([
            "source.zig comment.line.documentation",
            "source.zig comment.line.documentation punctuation",
        ], s["doc"]),
    ]


def build_theme(palette_path):
    pal = json.loads(palette_path.read_text())
    u, s = pal["ui"], pal["syntax"]
    theme = {
        "name": pal["name"],
        "$schema": "vscode://schemas/color-theme",
        "type": pal["type"],
        "semanticHighlighting": True,
        "colors": ui_colors(u, s),
        "tokenColors": general_rules(s) + zig_rules(s),
        "semanticTokenColors": semantic_rules(s, pal.get("boldFunctions", True)),
    }
    out = ROOT / "themes" / pal["file"]
    out.write_text(f"// Generated by build.py from {palette_path.relative_to(ROOT)}. Do not edit by hand.\n"
                   + json.dumps(theme, indent=2) + "\n")
    print("built", out.relative_to(ROOT))


VSIX_FILES = ["package.json", "README.md", "LICENSE", "CHANGELOG.md"]


def package():
    version = PKG["version"]
    files = VSIX_FILES + [str(p.relative_to(ROOT)) for d in ("themes", "syntaxes") for p in sorted((ROOT / d).glob("*.json"))]
    manifest = f"""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011" xmlns:d="http://schemas.microsoft.com/developer/vsx-schema-design/2011">
  <Metadata>
    <Identity Language="en-US" Id="{PKG['name']}" Version="{version}" Publisher="{PKG['publisher']}" />
    <DisplayName>{PKG['displayName']}</DisplayName>
    <Description xml:space="preserve">{PKG['description']}</Description>
    <Categories>Themes</Categories>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value="{PKG['engines']['vscode']}" />
    </Properties>
  </Metadata>
  <Installation>
    <InstallationTarget Id="Microsoft.VisualStudio.Code" />
  </Installation>
  <Dependencies />
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true" />
  </Assets>
</PackageManifest>
"""
    content_types = ('<?xml version="1.0" encoding="utf-8"?>\n'
                     '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                     '<Default Extension=".json" ContentType="application/json" />'
                     '<Default Extension=".md" ContentType="text/markdown" />'
                     '<Default Extension=".vsixmanifest" ContentType="text/xml" />'
                     '<Override PartName="/extension/LICENSE" ContentType="text/plain" />'
                     '</Types>\n')
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    out = dist / f"{PKG['name']}-{version}.vsix"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("extension.vsixmanifest", manifest)
        for f in files:
            z.write(ROOT / f, "extension/" + f)
    print("packed", out.relative_to(ROOT))
    return out


def bump_patch_version():
    """VS Code caches the active theme and does not re-read it when the same version
    is reinstalled, so every install gets a new patch version."""
    major, minor, patch = (int(x) for x in PKG["version"].split("."))
    PKG["version"] = f"{major}.{minor}.{patch + 1}"
    (ROOT / "package.json").write_text(json.dumps(PKG, indent=2) + "\n")
    print("version", PKG["version"])


def main():
    for p in sorted((ROOT / "palettes").glob("*.json")):
        build_theme(p)
    if "--package" in sys.argv or "--install" in sys.argv:
        if "--install" in sys.argv:
            bump_patch_version()
        vsix = package()
        if "--install" in sys.argv:
            subprocess.run(["code-oss", "--install-extension", str(vsix), "--force"], check=True)
            for old in (ROOT / "dist").glob(f"{PKG['name']}-*.vsix"):
                if old != vsix:
                    old.unlink()
            print("installed; run Developer: Reload Window")


if __name__ == "__main__":
    main()
