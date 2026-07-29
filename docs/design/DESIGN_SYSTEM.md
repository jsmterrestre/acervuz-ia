# acervuz.ia Design System & Wireframe Specifications

> Version 2.0 | Last updated: 2026-04-20 (rebrand from acervuz.ia)
> Target users: Lawyers (45-60yo), Associates (25-35yo), Paralegals
> Brand: Quiet, trustworthy, document-first, evidence-focused

### 1.0 Document-First Aesthetic
The interface is a continuation of the document, not a replacement for it. Surfaces are warm (Pergaminho `#F4F1EA`, not cool white). Serif type (Fraunces) signals brand and identity; sans-serif (Inter) signals action and UI. Gold/ochre is scarce — reserved for citations and the brand mark, never for decoration. See `docs/brand/BRAND_GUIDELINES.md` for full brand system.

---

## 1. Design Principles

### 1.1 Simplicity First
If a 55-year-old lawyer cannot use it within 2 minutes of first seeing the screen, it is too complex. Every screen must have a single, obvious primary action. Remove everything that does not directly help the user accomplish their goal.

### 1.2 Evidence-Based
Every AI answer must show its sources prominently. Citations are not secondary -- they are the core value proposition. Lawyers need to verify before they trust. The citation panel is always visible during chat.

### 1.3 Trust Through Transparency
- Show what the AI knows and what it does not
- Display confidence indicators when available
- Never hide uncertainty -- surface it clearly
- Show the exact document passage that supports each answer

### 1.4 Offline-Aware
Since this is an on-premise system, clear status indicators communicate system health at all times. Users must always know if the system is operational, degraded, or offline.

### 1.5 Accessibility (WCAG AA)
- All text meets minimum contrast ratio of 4.5:1
- Interactive elements meet 3:1 contrast ratio
- Minimum touch target: 44x44px
- Full keyboard navigation support
- Screen reader compatible with ARIA landmarks
- Font sizes never below 12px

---

## 2. Color System

### 2.1 Semantic Design Tokens

```css
/* Primary palette */
--color-primary:          #17233D;   /* Headers, primary buttons, navigation background */
--color-primary-light:    #2A3852;   /* Hover states on primary elements */
--color-primary-dark:     #0D1629;   /* Active/pressed states */

/* Accent palette (gold) */
--color-accent:           #B8863A;   /* Highlights, active states, ".ai" branding, citations */
--color-accent-light:     #D4A24C;   /* Hover on accent elements */
--color-accent-dark:      #8F6726;   /* Active/pressed accent */

/* Background palette */
--color-bg-primary:       #FFFFFF;   /* Main content background */
--color-bg-secondary:     #F4F1EA;   /* Sidebar backgrounds, cards */
--color-bg-tertiary:      #F1EEE6;   /* Hover rows, input backgrounds */

/* Text palette */
--color-text-primary:     #17233D;   /* Body text, headings */
--color-text-secondary:   #4A5468;   /* Secondary info, metadata */
--color-text-tertiary:    #8A93A3;   /* Placeholders, captions, timestamps */
--color-text-inverse:     #FFFFFF;   /* Text on dark/primary backgrounds */

/* Border */
--color-border:           #E2DFD6;   /* Default borders, dividers */
--color-border-focus:     #17233D;   /* Focus ring color */

/* Semantic status */
--color-success:          #2F7D5B;   /* Indexed, online, complete */
--color-success-bg:       #EAF3EE;   /* Success background */
--color-warning:          #B8863A;   /* Processing, degraded */
--color-warning-bg:       #FAF2DF;   /* Warning background */
--color-error:            #B23A3A;   /* Error, offline, failed */
--color-error-bg:         #F7E7E4;   /* Error background */
--color-info:             #2D5B8A;   /* Informational */
--color-info-bg:          #E6EEF5;   /* Info background */

/* Special */
--color-citation:         #B8863A;   /* Gold highlight for source references */
--color-citation-bg:      #FAF2DF;   /* Light gold background for citation cards */
--color-ai-message-bg:    #F4F1EA;   /* AI response bubble background */
--color-user-message-bg:  #17233D;   /* User message bubble background */
```

### 2.2 Contrast Ratios (WCAG AA Verified)
| Foreground        | Background     | Ratio  | Pass |
|-------------------|----------------|--------|------|
| #17233D (text)    | #FFFFFF (bg)   | 16.4:1 | AAA  |
| #4A5468 (text)    | #FFFFFF (bg)   | 9.6:1  | AAA  |
| #8A93A3 (text)    | #FFFFFF (bg)   | 4.7:1  | AA   |
| #FFFFFF (text)    | #17233D (bg)   | 14.2:1 | AAA  |
| #FFFFFF (text)    | #B8863A (bg)   | 3.2:1  | AA*  |
| #17233D (text)    | #B8863A (bg)   | 4.5:1  | AA   |

*Note: White on gold (#B8863A) is only used for large text (18px+). For small text on gold backgrounds, use #17233D instead.

### 2.3 Dark Mode (Phase 2)
```css
--color-primary:          #2A3852;
--color-bg-primary:       #17233D;
--color-bg-secondary:     #1E293B;
--color-bg-tertiary:      #4A5468;
--color-text-primary:     #F1EEE6;
--color-text-secondary:   #CBD5E1;
--color-text-tertiary:    #94A3B8;
--color-border:           #4A5468;
--color-accent:           #D4A24C;   /* Slightly lighter gold for dark bg */
```

---

## 3. Typography Scale

```css
--font-family:            'Inter', system-ui, -apple-system, BlinkMacSystemFont, sans-serif;

/* Scale */
--text-xs:    0.75rem / 1rem;      /* 12px - captions, timestamps */
--text-sm:    0.875rem / 1.25rem;  /* 14px - secondary text, metadata, badges */
--text-base:  1rem / 1.5rem;       /* 16px - body text, chat messages */
--text-lg:    1.125rem / 1.75rem;  /* 18px - subtitles, card titles */
--text-xl:    1.25rem / 1.75rem;   /* 20px - section headers */
--text-2xl:   1.5rem / 2rem;       /* 24px - page titles */
--text-3xl:   1.875rem / 2.25rem;  /* 30px - hero text, login title */

/* Weights */
--font-weight-normal:     400;     /* Body text */
--font-weight-medium:     500;     /* Labels, metadata */
--font-weight-semibold:   600;     /* Subtitles, card headers */
--font-weight-bold:       700;     /* Page titles, emphasis */

/* Letter spacing */
--tracking-tight:        -0.025em; /* Headings */
--tracking-normal:        0;       /* Body */
--tracking-wide:          0.025em; /* Caps labels, badges */
```

### Usage Guidelines
| Context               | Size      | Weight   | Color            |
|-----------------------|-----------|----------|------------------|
| Page title            | text-2xl  | Bold     | text-primary     |
| Section header        | text-xl   | Semibold | text-primary     |
| Card title            | text-lg   | Semibold | text-primary     |
| Body / chat messages  | text-base | Normal   | text-primary     |
| Labels                | text-sm   | Medium   | text-secondary   |
| Metadata / timestamps | text-xs   | Normal   | text-tertiary    |
| Button text           | text-sm   | Semibold | (varies)         |
| Chat input            | text-base | Normal   | text-primary     |

---

## 4. Spacing & Layout

### 4.1 Spacing Scale (base unit: 4px)
```
--space-1:    4px
--space-2:    8px
--space-3:    12px
--space-4:    16px
--space-5:    20px
--space-6:    24px
--space-8:    32px
--space-10:   40px
--space-12:   48px
--space-16:   64px
```

### 4.2 Layout Dimensions
```
--max-content-width:     1280px
--sidebar-left-width:    280px    /* Conversation list */
--sidebar-right-width:   320px    /* Sources panel */
--top-bar-height:        56px
--chat-input-height:     64px     /* Minimum, expands with content */
--chat-input-max-height: 200px
```

### 4.3 Border Radius
```
--radius-sm:   4px     /* Badges, tags, small elements */
--radius-md:   8px     /* Buttons, inputs, cards */
--radius-lg:   12px    /* Modals, panels */
--radius-xl:   16px    /* Chat bubbles */
--radius-2xl:  24px    /* Floating elements, chat input */
--radius-full: 9999px  /* Avatars, circular buttons */
```

### 4.4 Elevation (Shadows)
```
--shadow-sm:    0 1px 2px rgba(0,0,0,0.05);
--shadow-md:    0 4px 6px -1px rgba(0,0,0,0.1);
--shadow-lg:    0 10px 15px -3px rgba(0,0,0,0.1);
--shadow-xl:    0 20px 25px -5px rgba(0,0,0,0.1);
```

---

## 5. Component Library Specification

### 5.1 Buttons

```
PRIMARY BUTTON                    SECONDARY BUTTON
┌───────────────────┐             ┌───────────────────┐
│    Criar Conta    │             │    Cancelar       │
└───────────────────┘             └───────────────────┘
bg: #17233D                       bg: transparent
text: #FFFFFF                     border: 1px #17233D
hover-bg: #2A3852                 text: #17233D
                                  hover-bg: #F1EEE6

ACCENT BUTTON                     GHOST BUTTON
┌───────────────────┐
│  Nova Conversa +  │             Esqueci minha senha
└───────────────────┘             text: #17233D
bg: #B8863A                       hover: underline
text: #17233D
hover-bg: #D4A24C

DANGER BUTTON                     ICON BUTTON
┌───────────────────┐             ┌────┐
│  Excluir Documento│             │ 📎 │  (40x40px)
└───────────────────┘             └────┘
bg: #B23A3A                       bg: transparent
text: #FFFFFF                     hover-bg: #F1EEE6
```

**Sizes:**
| Size | Height | Padding (h) | Font    | Icon  |
|------|--------|-------------|---------|-------|
| sm   | 32px   | 12px        | text-xs | 16px  |
| md   | 40px   | 16px        | text-sm | 20px  |
| lg   | 48px   | 24px        | text-base| 24px |

**States:** default, hover, active, focus (2px ring offset), disabled (opacity 0.5, no pointer)

### 5.2 Input Fields

```
DEFAULT INPUT
┌─────────────────────────────────────┐
│ Placeholder text                    │
└─────────────────────────────────────┘
height: 40px
border: 1px #E2DFD6
border-radius: 8px
padding: 0 12px
font: text-base

FOCUSED INPUT
╔═════════════════════════════════════╗
║ User typing...                     ║
╚═════════════════════════════════════╝
border: 2px #17233D
ring: 3px rgba(11,31,58,0.1)

ERROR INPUT
┌─────────────────────────────────────┐
│ Invalid value                       │
└─────────────────────────────────────┘
⚠ Mensagem de erro aqui
border: 2px #B23A3A
error-text: text-sm #B23A3A

CHAT INPUT (special - bottom of chat area)
┌────────────────────────────────────────────────────────────┐
│ 📎 │ Pergunte sobre seus documentos...          │  ➤ Send │
└────────────────────────────────────────────────────────────┘
height: min 56px, max 200px (auto-expand)
border-radius: 24px
bg: #FFFFFF
border: 1px #E2DFD6
shadow: shadow-md
padding: 12px 16px

SEARCH INPUT (with filter chips)
┌──────────────────────────────────────────────────────────┐
│ 🔍 │ Pesquisar documentos...                             │
├──────────────────────────────────────────────────────────┤
│ [Cliente: Silva ×] [Tipo: Petição ×]  [+ Filtro]        │
└──────────────────────────────────────────────────────────┘
```

### 5.3 Cards

```
DOCUMENT CARD
┌──────────────────────────────────┐
│ ┌────────┐                       │
│ │  PDF   │  Petição Inicial     │
│ │ icon   │  Proc. 1234-56       │
│ └────────┘                       │
│                                  │
│ [Cliente: Silva] [Cível]         │
│                                  │
│ Indexado ●    Atualizado 2h atrás│
└──────────────────────────────────┘
bg: #FFFFFF
border: 1px #E2DFD6
border-radius: 12px
padding: 16px
hover: shadow-md, border-color #CBD5E1

CITATION CARD (gold left border)
┌──────────────────────────────────────┐
│▌ "O réu deve ser notificado no      │
│▌  prazo de 15 dias conforme art.    │
│▌  335 do CPC..."                    │
│▌                                    │
│▌  📄 Petição Inicial - p. 12       │
│▌  Relevância: ████░░ 78%           │
│▌  [Ver documento]                   │
└──────────────────────────────────────┘
bg: #FAF2DF
border-left: 4px solid #B8863A
border-radius: 8px
padding: 12px 16px

CONVERSATION CARD (sidebar item)
┌──────────────────────────────────────┐
│ Pesquisa sobre prescrição            │
│ "Conforme os documentos ana..."      │
│ Hoje, 14:32     3 fontes            │
└──────────────────────────────────────┘
Active state:
bg: #F1EEE6
border-left: 3px solid #B8863A

AI MESSAGE BUBBLE
┌──────────────────────────────────────────────────┐
│ 🤖                                               │
│ Com base nos documentos analisados, o prazo      │
│ prescricional aplicável é de 3 anos, conforme    │
│ o art. 206, §3° do Código Civil [1].             │
│                                                  │
│ O entendimento do STJ consolida... [2]           │
│                                                  │
│ [1] Petição Inicial p.5  [2] Jurisprudência p.2  │
│                                                  │
│ 📋 Copiar   📤 Exportar   👍 👎                  │
└──────────────────────────────────────────────────┘
bg: #F4F1EA
border-radius: 16px 16px 16px 4px
Citation markers: text #B8863A, bold, clickable

USER MESSAGE BUBBLE
                    ┌──────────────────────────────┐
                    │ Qual o prazo prescricional    │
                    │ para o caso Silva vs. Santos? │
                    └──────────────────────────────┘
                    bg: #17233D
                    text: #FFFFFF
                    border-radius: 16px 16px 4px 16px
```

### 5.4 Badges & Tags

```
STATUS BADGES
  ┌─────────┐  ┌────────────┐  ┌───────┐  ┌──────────┐
  │● Indexado│  │◌ Processando│  │✕ Erro │  │○ Pendente│
  └─────────┘  └────────────┘  └───────┘  └──────────┘
  bg: #EAF3EE   bg: #FAF2DF     bg:#F7E7E4  bg: #F1EEE6
  text:#2F7D5B  text:#B8863A    text:#B23A3A text:#8A93A3

METADATA TAGS
  ┌──────────────┐  ┌──────────┐  ┌───────────┐
  │ 👤 Silva     │  │ 📁 Cível │  │ 📄 Petição│
  └──────────────┘  └──────────┘  └───────────┘
  bg: #F1EEE6
  text: #4A5468
  border-radius: 4px
  padding: 2px 8px
  font: text-xs, medium

REMOVABLE TAG (in filters)
  ┌─────────────────┐
  │ Cliente: Silva ✕ │
  └─────────────────┘
  bg: #17233D
  text: #FFFFFF
  border-radius: 4px
```

### 5.5 Navigation

```
TOP BAR (56px height, full width)
┌──────────────────────────────────────────────────────────────────────┐
│ acervuz.ia │ 🔍 Pesquisar...                    │ 🟢 │ 🔔 │ [JL] │
└──────────────────────────────────────────────────────────────────────┘
bg: #17233D
Logo: "Acervus" in white, ".ai" in #B8863A
System indicator: green dot = online, yellow = degraded, red = offline
Avatar: initials in circle, #B8863A bg

LEFT SIDEBAR (280px)
┌──────────────────────────┐
│ [+ Nova Conversa]        │  <-- Accent button
│                          │
│ 🔍 Buscar conversas...  │
│                          │
│ HOJE                     │
│ ┌──────────────────────┐ │
│ │▌Prescrição caso Silva│ │  <-- Active (gold border)
│ │ "O prazo é de 3..."  │ │
│ │ 14:32    3 fontes    │ │
│ └──────────────────────┘ │
│ ┌──────────────────────┐ │
│ │ Análise contratual   │ │
│ │ "O contrato prev..." │ │
│ │ 11:05    5 fontes    │ │
│ └──────────────────────┘ │
│                          │
│ ONTEM                    │
│ ┌──────────────────────┐ │
│ │ Dúvidas trabalhistas │ │
│ │ "Segundo o art..."   │ │
│ │ 16:45    2 fontes    │ │
│ └──────────────────────┘ │
│                          │
│ ...                      │
└──────────────────────────┘
bg: #F4F1EA
border-right: 1px #E2DFD6
```

### 5.6 Modals

```
UPLOAD MODAL
┌──────────────────────────────────────────────┐
│ Enviar Documentos                        [✕] │
├──────────────────────────────────────────────┤
│                                              │
│  ┌ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐  │
│  │                                       │  │
│  │    📄 Arraste arquivos aqui           │  │
│  │    ou clique para selecionar          │  │
│  │                                       │  │
│  │    PDF, DOCX, TXT (max 50MB)         │  │
│  │                                       │  │
│  └ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘  │
│                                              │
│  Metadados (opcional):                       │
│  ┌─────────────────┐ ┌────────────────────┐  │
│  │ Cliente          │ │ Tipo de documento  │  │
│  └─────────────────┘ └────────────────────┘  │
│  ┌─────────────────┐ ┌────────────────────┐  │
│  │ Processo/Caso    │ │ Tags              │  │
│  └─────────────────┘ └────────────────────┘  │
│                                              │
│           [Cancelar]  [■ Enviar Documentos]  │
└──────────────────────────────────────────────┘
bg: #FFFFFF
overlay: rgba(0,0,0,0.5)
border-radius: 12px
shadow: shadow-xl
max-width: 560px

CONFIRMATION DIALOG
┌──────────────────────────────────────┐
│ ⚠ Confirmar exclusão                │
├──────────────────────────────────────┤
│                                      │
│ Deseja realmente excluir o           │
│ documento "Petição Inicial"?         │
│                                      │
│ Esta ação não pode ser desfeita.     │
│                                      │
│        [Cancelar]  [■ Excluir]       │
└──────────────────────────────────────┘
max-width: 420px
```

### 5.7 System Status Indicator

```
ONLINE (default)
  🟢 Sistema operacional

DEGRADED
  🟡 Processamento lento

OFFLINE
  🔴 Sistema indisponível

Expanded status (click to reveal):
┌──────────────────────────────┐
│ Status do Sistema            │
│                              │
│ LLM:        🟢 Operacional  │
│ Indexação:   🟢 Operacional  │
│ Banco:       🟢 Operacional  │
│ Armazenamento: 45% usado    │
│                              │
│ Última verificação: 14:32    │
└──────────────────────────────┘
```

### 5.8 Streaming / Loading States

```
AI TYPING INDICATOR
┌──────────────────────────────────────┐
│ 🤖  ● ● ●                           │
└──────────────────────────────────────┘

AI STREAMING (typewriter)
┌──────────────────────────────────────┐
│ 🤖                                   │
│ Com base nos documentos analisados,  │
│ o prazo prescricional aplicável é█   │
│                                      │
│ ◌ Lendo o acervo...               │
└──────────────────────────────────────┘

INDEXING PROGRESS
┌──────────────────────────────────────┐
│ 📄 contrato_social.pdf               │
│ ████████████░░░░░░░░ 62%            │
│ Extraindo texto...                   │
└──────────────────────────────────────┘
```

---

## 6. Screen Wireframes

### Screen 1: Login

```
┌─────────────────────────────────────────────────────────┐
│                                                         │
│                                                         │
│                                                         │
│                  ┌─────────────────┐                    │
│                  │                 │                    │
│                  │   acervuz.ia    │                    │
│                  │                 │                    │
│                  │  [logo mark]    │                    │
│                  │                 │                    │
│                  └─────────────────┘                    │
│                                                         │
│           Pesquisa jurídica inteligente                  │
│                                                         │
│          ┌─────────────────────────────┐                │
│          │ ✉  Email                    │                │
│          └─────────────────────────────┘                │
│          ┌─────────────────────────────┐                │
│          │ 🔒 Senha               [👁] │                │
│          └─────────────────────────────┘                │
│                                                         │
│          ┌─────────────────────────────┐                │
│          │      ■■■ Entrar ■■■        │                │
│          └─────────────────────────────┘                │
│                                                         │
│              Esqueci minha senha                         │
│                                                         │
│                                                         │
│          ─────── Sistema local ───────                  │
│          🟢 Conectado ao servidor                       │
│             v1.0.0 | Rede interna                       │
│                                                         │
└─────────────────────────────────────────────────────────┘

Layout:
- Centered vertically and horizontally
- max-width: 400px for the form
- bg: #FFFFFF
- Logo: "Acervus" in #17233D bold, ".ai" in #B8863A
- Tagline: text-lg, #8A93A3
- Input fields: md size (40px height)
- Button: Primary, lg size, full width
- "Esqueci minha senha": Ghost link
- System status: bottom, text-sm, #8A93A3
- Green dot: #2F7D5B for connected
```

### Screen 2: Chat (MAIN SCREEN)

```
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│ TOP BAR (56px)                                                                          │
│ acervuz.ia    │  🔍 Pesquisar em todos os documentos...               │ 🟢 │ 🔔 │ [CM]│
├────────────────┬─────────────────────────────────────────────────────┬───────────────────┤
│ LEFT SIDEBAR   │ CHAT AREA                                          │ RIGHT SIDEBAR     │
│ (280px)        │ (flexible width)                                   │ (320px)           │
│                │                                                     │                   │
│ ┌────────────┐ │                                                     │ FONTES            │
│ │+ Nova      │ │                                                     │ CITADAS           │
│ │  Conversa  │ │  Prescrição caso Silva vs. Santos                   │                   │
│ └────────────┘ │  ─────────────────────────────────                  │ 3 documentos      │
│                │                                                     │ encontrados       │
│ 🔍 Buscar...  │                                                     │                   │
│                │               ┌──────────────────────────────────┐  │ ┌───────────────┐ │
│ HOJE           │               │ Qual o prazo prescricional para │  │ │▌📄 Petição    │ │
│ ┌────────────┐ │               │ o caso Silva vs. Santos?        │  │ │▌   Inicial    │ │
│ │▌Prescrição │ │               └──────────────────────────────────┘  │ │▌              │ │
│ │ caso Silva │ │                                      14:30          │ │▌ p. 5, 12    │ │
│ │ "O prazo é"│ │                                                     │ │▌ Rel: 92%    │ │
│ │ 14:32  3ft │ │  ┌──────────────────────────────────────────────┐  │ │▌              │ │
│ └────────────┘ │  │ 🤖 Acervus                                  │  │ │▌ [Ver doc]   │ │
│ ┌────────────┐ │  │                                              │  │ └───────────────┘ │
│ │ Análise    │ │  │ Com base nos documentos analisados, o prazo │  │                   │
│ │ contratual │ │  │ prescricional aplicável é de **3 anos**,    │  │ ┌───────────────┐ │
│ │ "O contrat"│ │  │ conforme o art. 206, §3° do Código          │  │ │▌📄 Jurisprud.│ │
│ │ 11:05  5ft │ │  │ Civil [1].                                  │  │ │▌   STJ       │ │
│ └────────────┘ │  │                                              │  │ │▌              │ │
│                │  │ Especificamente:                             │  │ │▌ p. 2-4      │ │
│ ONTEM          │  │                                              │  │ │▌ Rel: 85%    │ │
│ ┌────────────┐ │  │ - A petição inicial (p. 5) estabelece que  │  │ │▌              │ │
│ │ Dúvidas    │ │  │   o fato ocorreu em 12/03/2023 [1]         │  │ │▌ [Ver doc]   │ │
│ │ trabalhist.│ │  │                                              │  │ └───────────────┘ │
│ │ "Segundo o"│ │  │ - O STJ consolidou entendimento de que     │  │                   │
│ │ 16:45  2ft │ │  │   ações de reparação civil prescrevem      │  │ ┌───────────────┐ │
│ └────────────┘ │  │   em 3 anos (REsp 1.234.567) [2]           │  │ │▌📄 Contrato  │ │
│                │  │                                              │  │ │▌   Social    │ │
│ SEMANA PASSADA │  │ - O contrato social (cláusula 8ª)          │  │ │▌              │ │
│ ┌────────────┐ │  │   prevê foro de São Paulo [3]              │  │ │▌ p. 8        │ │
│ │ Recurso    │ │  │                                              │  │ │▌ Rel: 71%    │ │
│ │ especial   │ │  │ ⚠ Nota: Não encontrei documentos sobre     │  │ │▌              │ │
│ │ "O recurso"│ │  │ eventuais causas suspensivas da prescrição. │  │ │▌ [Ver doc]   │ │
│ │ 08/04  7ft │ │  │ Recomendo verificar manualmente.            │  │ └───────────────┘ │
│ └────────────┘ │  │                                              │  │                   │
│                │  │ [1] Petição Inicial p.5                     │  │ ─────────────────  │
│                │  │ [2] Jurisprud. STJ p.2                      │  │                   │
│                │  │ [3] Contrato Social p.8                     │  │ Dica: Clique em   │
│                │  │                                              │  │ uma citação [n]   │
│                │  │ 📋 Copiar  📤 Exportar  👍 👎               │  │ no chat para ver  │
│                │  │                                              │  │ o trecho aqui.    │
│                │  └──────────────────────────────────────────────┘  │                   │
│                │                                          14:32     │                   │
│                │                                                     │                   │
│                │                                                     │                   │
│                ├─────────────────────────────────────────────────────┤                   │
│                │                                                     │                   │
│                │  ┌──────────────────────────────────────────────┐  │                   │
│                │  │ 📎 │ Pergunte sobre seus documentos...  │ ➤ │  │                   │
│                │  └──────────────────────────────────────────────┘  │                   │
│                │                                                     │                   │
├────────────────┴─────────────────────────────────────────────────────┴───────────────────┤
│ 💬 Chat    📄 Documentos    ⚙ Admin                                            v1.0.0  │
└──────────────────────────────────────────────────────────────────────────────────────────┘

DETAILED SPECIFICATIONS:

Top Bar:
- Height: 56px
- bg: #17233D
- Logo: "Acervus" white 600 weight, ".ai" #B8863A 700 weight, text-xl
- Global search: width ~400px, bg rgba(255,255,255,0.1), text white, placeholder rgba(255,255,255,0.5)
- Status dot: 8px circle, color per system status
- Notification bell: white icon, red badge with count if any
- User avatar: 32px circle, #B8863A bg, white initials, text-sm semibold

Left Sidebar:
- Width: 280px
- bg: #F4F1EA
- "Nova Conversa" button: full width, accent style (#B8863A bg)
- Search: ghost style, icon + placeholder
- Date groups: text-xs, semibold, #8A93A3, uppercase
- Conversation cards: padding 12px, border-radius 8px
  - Active: bg #F1EEE6, left border 3px #B8863A
  - Hover: bg #F1EEE6
  - Title: text-sm semibold, single line truncate
  - Preview: text-xs, #8A93A3, single line truncate
  - Footer: text-xs, #94A3B8, timestamp left, source count right

Chat Area:
- bg: #FFFFFF
- Conversation title: text-xl semibold, top of chat, border-bottom #E2DFD6
- Messages: max-width 680px, centered
- User bubbles: bg #17233D, text white, align right, radius 16px 16px 4px 16px
- AI bubbles: bg #F4F1EA, text #17233D, align left, radius 16px 16px 16px 4px
- Citation markers [1] [2]: inline, #B8863A, bold, cursor pointer
  - On hover: gold pulse animation, corresponding source card highlights
- Warning box (inside AI message): bg #FAF2DF, border-left 3px #B8863A
- Action buttons below AI messages: ghost style, text-xs
- Timestamp: text-xs, #94A3B8, below each message group

Chat Input:
- Fixed to bottom of chat area
- Container: padding 16px
- Input: height min 56px, border-radius 24px, border 1px #E2DFD6, shadow-md
- Attach button (📎): left side, 40px icon button, ghost
- Send button (➤): right side, 40px circle, #17233D bg, white icon
  - Disabled state when input empty: opacity 0.3
- Textarea: auto-expand up to 200px

Right Sidebar (Sources Panel):
- Width: 320px
- bg: #FFFFFF
- border-left: 1px #E2DFD6
- Header: "FONTES CITADAS" text-xs semibold uppercase #8A93A3
- Subtitle: "X documentos encontrados" text-xs #94A3B8
- Citation cards: stacked vertically, 8px gap
  - border-left: 4px #B8863A
  - bg: #FAF2DF
  - border-radius: 8px
  - Document icon + name: text-sm semibold
  - Pages: text-xs #8A93A3
  - Relevance bar: 60px wide, height 4px, fill #B8863A proportional
  - "Ver documento" link: text-xs #17233D underline
- Highlight state: when citation [n] is hovered in chat, corresponding card
  gets border-left 4px #8F6726, shadow-md, slight scale(1.02)
- Tip text at bottom: text-xs #94A3B8 italic

Bottom Bar (optional, for mobile/tablet):
- Height: 48px
- bg: #FFFFFF
- border-top: 1px #E2DFD6
- Icons: Chat, Documents, Admin
- Active: #B8863A, inactive: #8A93A3
```

### Screen 2b: Chat - Empty State (New Conversation)

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ TOP BAR                                                                     │
├────────────────┬────────────────────────────────────────┬───────────────────┤
│ LEFT SIDEBAR   │                                        │                   │
│                │                                        │ FONTES            │
│ [+ Nova Conv.] │                                        │ CITADAS           │
│                │                                        │                   │
│ 🔍 Buscar...  │       ┌──────────────────────┐         │ Nenhuma conversa  │
│                │       │                      │         │ selecionada.      │
│ HOJE           │       │    acervuz.ia        │         │                   │
│ ┌────────────┐ │       │                      │         │ Inicie uma nova   │
│ │ Prescrição │ │       │    Como posso        │         │ conversa para     │
│ │ caso Silva │ │       │    ajudar?           │         │ ver as fontes     │
│ └────────────┘ │       │                      │         │ aqui.             │
│ ┌────────────┐ │       └──────────────────────┘         │                   │
│ │ Análise    │ │                                        │                   │
│ │ contratual │ │  Sugestões:                            │                   │
│ └────────────┘ │                                        │                   │
│                │  ┌──────────────┐ ┌──────────────┐     │                   │
│                │  │ 📋 Resumir um│ │ 🔍 Pesquisar │     │                   │
│                │  │ documento    │ │ jurisprud.   │     │                   │
│                │  └──────────────┘ └──────────────┘     │                   │
│                │  ┌──────────────┐ ┌──────────────┐     │                   │
│                │  │ ⚖ Analisar  │ │ 📝 Redigir   │     │                   │
│                │  │ contrato     │ │ petição      │     │                   │
│                │  └──────────────┘ └──────────────┘     │                   │
│                │                                        │                   │
│                ├────────────────────────────────────────┤                   │
│                │ 📎 │ Pergunte sobre seus docs... │ ➤  │                   │
│                │                                        │                   │
└────────────────┴────────────────────────────────────────┴───────────────────┘

Empty State Specifications:
- Centered logo + greeting: text-2xl semibold
- Suggestion cards: 2x2 grid, border 1px #E2DFD6, radius 12px
  - padding 16px, hover bg #F4F1EA, cursor pointer
  - Icon + label: text-sm medium
  - On click: populate chat input with a starter prompt
```

### Screen 2c: Chat - Streaming State

```
┌──────────────────────────────────────────────────────────────────┐
│ CHAT AREA (during streaming)                                    │
│                                                                  │
│               ┌──────────────────────────────────────┐          │
│               │ Qual o prazo prescricional para      │          │
│               │ o caso Silva vs. Santos?             │          │
│               └──────────────────────────────────────┘          │
│                                                                  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │ 🤖 Acervus                                               │  │
│  │                                                           │  │
│  │ Com base nos documentos analisados, o prazo               │  │
│  │ prescricional aplicável é de **3 anos**█                  │  │
│  │                                                           │  │
│  │ ┌─────────────────────────────────────┐                   │  │
│  │ │ ◌ Lendo o acervo...              │                   │  │
│  │ │ ████████████░░░░░░░░               │                   │  │
│  │ │ Analisando 3 documentos            │                   │  │
│  │ └─────────────────────────────────────┘                   │  │
│  │                                                           │  │
│  │ [■ Parar geração]                                        │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │ 📎 │                                           │ ➤ (dim) │  │
│  └───────────────────────────────────────────────────────────┘  │
│  Input disabled during streaming                                 │
└──────────────────────────────────────────────────────────────────┘

Streaming specs:
- Cursor (█): blinking at 530ms interval, #17233D
- Progress indicator: below partial text
- "Parar geração" button: secondary style, appears during streaming
- Chat input: disabled, send button dimmed (opacity 0.3)
- Sources panel: cards appear progressively as citations are generated
```

### Screen 3: Documents

```
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│ TOP BAR                                                                                  │
│ acervuz.ia    │  🔍 Pesquisar documentos...                          │ 🟢 │ 🔔 │ [CM] │
├──────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                          │
│  Documentos                                                [📋 Lista] [▦ Grade]         │
│                                                                                          │
│  ┌─────────────────────────────────────────────────────────────────────────────────────┐ │
│  │                                                                                     │ │
│  │         📄 Arraste documentos aqui para enviar                                     │ │
│  │            ou  [Selecionar arquivos]                                                │ │
│  │            PDF, DOCX, TXT  |  Máximo 50MB por arquivo                              │ │
│  │                                                                                     │ │
│  └─────────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                          │
│  ┌──────────────────────────────────────────────────────────────────────────────┐        │
│  │ 🔍 Filtrar documentos...        [Cliente ▾] [Tipo ▾] [Status ▾] [Data ▾]   │        │
│  └──────────────────────────────────────────────────────────────────────────────┘        │
│                                                                                          │
│  Filtros ativos: [Cliente: Silva ✕] [Status: Indexado ✕]           Limpar filtros       │
│                                                                                          │
│  ☑ Selecionar todos     3 selecionados: [📥 Baixar] [🗑 Excluir] [🏷 Editar tags]     │
│                                                                                          │
│  GRID VIEW:                                                                              │
│  ┌────────────────────┐  ┌────────────────────┐  ┌────────────────────┐                 │
│  │ ☑                  │  │ ☐                  │  │ ☑                  │                 │
│  │  ┌──────────────┐  │  │  ┌──────────────┐  │  │  ┌──────────────┐  │                 │
│  │  │     PDF      │  │  │  │    DOCX      │  │  │  │     PDF      │  │                 │
│  │  │     📄       │  │  │  │     📄       │  │  │  │     📄       │  │                 │
│  │  │              │  │  │  │              │  │  │  │              │  │                 │
│  │  └──────────────┘  │  │  └──────────────┘  │  │  └──────────────┘  │                 │
│  │                     │  │                     │  │                     │                 │
│  │  Petição Inicial    │  │  Contrato Social    │  │  Jurisprudência    │                 │
│  │  Proc. 1234-56      │  │  Emp. ABC Ltda      │  │  REsp 1.234.567   │                 │
│  │                     │  │                     │  │                     │                 │
│  │  [👤 Silva] [Cível] │  │  [👤 ABC] [Empres.] │  │  [👤 Silva] [STJ]  │                 │
│  │                     │  │                     │  │                     │                 │
│  │  ● Indexado         │  │  ◌ Processando...   │  │  ● Indexado         │                 │
│  │  2h atrás    1.2MB  │  │  Agora       3.4MB  │  │  1d atrás    800KB │                 │
│  └────────────────────┘  └────────────────────┘  └────────────────────┘                 │
│                                                                                          │
│  ┌────────────────────┐  ┌────────────────────┐  ┌────────────────────┐                 │
│  │ ☐                  │  │ ☑                  │  │ ☐                  │                 │
│  │  ┌──────────────┐  │  │  ┌──────────────┐  │  │  ┌──────────────┐  │                 │
│  │  │     PDF      │  │  │  │     TXT      │  │  │  │     PDF      │  │                 │
│  │  │     📄       │  │  │  │     📄       │  │  │  │     📄       │  │                 │
│  │  └──────────────┘  │  │  └──────────────┘  │  │  └──────────────┘  │                 │
│  │                     │  │                     │  │                     │                 │
│  │  Procuração        │  │  Ata de Audiência   │  │  Recurso Especial  │                 │
│  │  Proc. 1234-56      │  │  Proc. 5678-90      │  │  Proc. 1234-56     │                 │
│  │                     │  │                     │  │                     │                 │
│  │  [👤 Silva] [Proc.] │  │  [👤 Santos] [Ata]  │  │  [👤 Silva] [Rec.] │                 │
│  │                     │  │                     │  │                     │                 │
│  │  ✕ Erro indexação   │  │  ● Indexado         │  │  ○ Pendente         │                 │
│  │  30min       500KB  │  │  3d atrás    200KB  │  │  Agora       2.1MB │                 │
│  └────────────────────┘  └────────────────────┘  └────────────────────┘                 │
│                                                                                          │
│  LIST VIEW (alternative):                                                                │
│  ┌──────────────────────────────────────────────────────────────────────────────────┐    │
│  │ ☐  │ 📄 │ Nome              │ Cliente  │ Tipo     │ Status    │ Data     │ Tam. │    │
│  ├──────────────────────────────────────────────────────────────────────────────────┤    │
│  │ ☑  │ PDF│ Petição Inicial   │ Silva    │ Petição  │ ● Indexado│ 10/04/26 │ 1.2MB│    │
│  │ ☐  │ DOC│ Contrato Social   │ ABC      │ Contrato │ ◌ Process.│ 12/04/26 │ 3.4MB│    │
│  │ ☑  │ PDF│ Jurisprudência    │ Silva    │ Jurisp.  │ ● Indexado│ 09/04/26 │ 800KB│    │
│  │ ☐  │ PDF│ Procuração        │ Silva    │ Procur.  │ ✕ Erro   │ 12/04/26 │ 500KB│    │
│  └──────────────────────────────────────────────────────────────────────────────────┘    │
│                                                                                          │
│  Mostrando 1-6 de 142 documentos                              [< 1  2  3 ... 24 >]     │
│                                                                                          │
├──────────────────────────────────────────────────────────────────────────────────────────┤
│ 💬 Chat    📄 Documentos    ⚙ Admin                                            v1.0.0  │
└──────────────────────────────────────────────────────────────────────────────────────────┘

Document Screen Specifications:
- Upload area: dashed border 2px #CBD5E1, border-radius 12px, bg #F4F1EA
  - Drag active: border #B8863A, bg #FAF2DF
- Filter bar: inline dropdowns with chip output below
- Document cards (grid): 280px min-width, auto-fill grid
  - Thumbnail: 100% width, 120px height, bg #F1EEE6 with type icon
  - Checkbox: top-left corner, 20px, visible on hover + when selected
  - Title: text-sm semibold, 2 lines max
  - Subtitle: text-xs #8A93A3
  - Tags: metadata badges below
  - Status: badge at bottom-left
  - Timestamp + size: text-xs #94A3B8 at bottom
- Bulk actions bar: appears when items selected, bg #F1EEE6, sticky
- Pagination: bottom, standard prev/next with page numbers
- Error card: red status badge, click to retry indexing
```

### Screen 4: Admin Panel

```
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│ TOP BAR                                                                                  │
│ acervuz.ia    │  🔍 Pesquisar...                                     │ 🟢 │ 🔔 │ [CM] │
├──────────────────────────────────────────────────────────────────────────────────────────┤
│                                                                                          │
│  Administração                                                                           │
│                                                                                          │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐                                   │
│  │ Usuários │ │ Auditoria│ │ Sistema  │ │ Config.  │                                   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘                                   │
│                                                                                          │
│  ═══════════════════════════════════════════════════════════════════                     │
│                                                                                          │
│  TAB: USUARIOS                                                                           │
│  ────────────────────────────────────────────────────────────────                        │
│                                                                                          │
│  [+ Novo Usuário]                           🔍 Buscar usuários...                       │
│                                                                                          │
│  ┌──────────────────────────────────────────────────────────────────────────────────┐    │
│  │  Nome               │ Email                  │ Função      │ Status  │ Ações    │    │
│  ├──────────────────────────────────────────────────────────────────────────────────┤    │
│  │  Dra. Camila Mendes │ camila@escritorio.com  │ Advogada    │ ● Ativo │ [✏][🗑] │    │
│  │  Dr. Ricardo Souza  │ ricardo@escritorio.com │ Advogado    │ ● Ativo │ [✏][🗑] │    │
│  │  Ana Costa          │ ana@escritorio.com     │ Paralegista │ ● Ativo │ [✏][🗑] │    │
│  │  João Admin         │ joao@escritorio.com    │ Admin       │ ● Ativo │ [✏][🗑] │    │
│  │  Maria Silva        │ maria@escritorio.com   │ Advogada    │ ○ Inativo│ [✏][🗑] │    │
│  └──────────────────────────────────────────────────────────────────────────────────┘    │
│                                                                                          │
│  Roles (RBAC):                                                                           │
│  ┌─────────────────────────────────────────────────────────────────────────────┐         │
│  │ Função       │ Chat │ Documentos │ Upload │ Excluir docs │ Admin │ Audit  │         │
│  ├─────────────────────────────────────────────────────────────────────────────┤         │
│  │ Admin        │  ✓   │     ✓      │   ✓    │      ✓       │   ✓   │   ✓    │         │
│  │ Advogado(a)  │  ✓   │     ✓      │   ✓    │      ✓       │   ✕   │   ✕    │         │
│  │ Paralegista  │  ✓   │     ✓      │   ✓    │      ✕       │   ✕   │   ✕    │         │
│  └─────────────────────────────────────────────────────────────────────────────┘         │
│                                                                                          │
│  ═══════════════════════════════════════════════════════════════════                     │
│                                                                                          │
│  TAB: AUDITORIA                                                                          │
│  ────────────────────────────────────────────────────────────────                        │
│                                                                                          │
│  Filtros: [Usuário ▾] [Ação ▾] [Data: 01/04 - 12/04]  [Aplicar]                        │
│                                                                                          │
│  ┌──────────────────────────────────────────────────────────────────────────────────┐    │
│  │  Data/Hora          │ Usuário         │ Ação              │ Detalhes            │    │
│  ├──────────────────────────────────────────────────────────────────────────────────┤    │
│  │  12/04/26 14:32     │ Dra. Camila     │ Chat: pergunta    │ "Prazo prescric..." │    │
│  │  12/04/26 14:30     │ Ana Costa       │ Upload documento  │ contrato_social.pdf │    │
│  │  12/04/26 11:05     │ Dr. Ricardo     │ Chat: pergunta    │ "Análise contrat.." │    │
│  │  12/04/26 10:22     │ Ana Costa       │ Upload documento  │ peticao_inicial.pdf │    │
│  │  11/04/26 16:45     │ Dra. Camila     │ Exportar resposta │ conversa #42        │    │
│  │  11/04/26 09:00     │ João Admin      │ Criar usuário     │ maria@escritorio    │    │
│  └──────────────────────────────────────────────────────────────────────────────────┘    │
│                                                                                          │
│  Mostrando 1-6 de 1.234 registros                             [< 1  2  3 ... 206 >]    │
│                                                                                          │
│  ═══════════════════════════════════════════════════════════════════                     │
│                                                                                          │
│  TAB: SISTEMA (Health Dashboard)                                                         │
│  ────────────────────────────────────────────────────────────────                        │
│                                                                                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐    │
│  │  LLM Local      │  │  Indexação       │  │  Banco de Dados │  │  Armazenamento  │    │
│  │                  │  │                  │  │                  │  │                  │    │
│  │  🟢 Operacional │  │  🟢 Operacional │  │  🟢 Operacional │  │  🟡 Atenção     │    │
│  │                  │  │                  │  │                  │  │                  │    │
│  │  Modelo: Llama3 │  │  Fila: 2 docs   │  │  Uptime: 45d    │  │  ████████░░      │    │
│  │  RAM: 12GB/32GB │  │  Velocidade: OK  │  │  Size: 2.3GB    │  │  78% (390GB)    │    │
│  │  GPU: 65% uso   │  │  Total: 142 docs │  │  Queries/h: 45  │  │  de 500GB       │    │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘  └─────────────────┘    │
│                                                                                          │
│  Fila de Indexação:                                                                      │
│  ┌──────────────────────────────────────────────────────────────────────────────────┐    │
│  │  📄 contrato_social.pdf    ████████████░░░░░░░░  62%   Extraindo texto...       │    │
│  │  📄 recurso_especial.pdf   ░░░░░░░░░░░░░░░░░░░░   0%   Aguardando na fila      │    │
│  └──────────────────────────────────────────────────────────────────────────────────┘    │
│                                                                                          │
├──────────────────────────────────────────────────────────────────────────────────────────┤
│ 💬 Chat    📄 Documentos    ⚙ Admin                                            v1.0.0  │
└──────────────────────────────────────────────────────────────────────────────────────────┘

Admin Specifications:
- Tab navigation: underline style, active tab #17233D with 2px bottom border
- Tables: striped rows (#F4F1EA alternate), hover row #F1EEE6
- Action buttons in table: icon-only, ghost style, 32px
- Health cards: 4-column grid, border 1px #E2DFD6, radius 12px
  - Status dot + text top
  - Key metrics below, text-sm
  - Warning card: border-color #B8863A instead of #E2DFD6
- Indexing queue: progress bars, #B8863A fill color
- Role matrix: simple checkmark table, read-only reference
- Audit filters: date range picker, dropdown selects
```

### Screen 5: Document Detail / Viewer

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ TOP BAR                                                                      │
│ acervuz.ia   │  🔍 ...                                  │ 🟢 │ 🔔 │ [CM]  │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  [← Voltar]   Petição Inicial - Proc. 1234-56                              │
│                                                                              │
│  ┌──────────────────────────────────┬───────────────────────────────────┐   │
│  │                                  │                                   │   │
│  │  VISUALIZADOR DE DOCUMENTO      │  METADADOS                       │   │
│  │                                  │                                   │   │
│  │  ┌────────────────────────────┐  │  Status: ● Indexado              │   │
│  │  │                            │  │  Enviado por: Ana Costa          │   │
│  │  │   [Conteúdo do documento   │  │  Data: 10/04/2026               │   │
│  │  │    renderizado aqui]       │  │  Tamanho: 1.2MB                 │   │
│  │  │                            │  │  Páginas: 23                    │   │
│  │  │   "O autor, Sr. José      │  │                                   │   │
│  │  │    Silva, vem por meio     │  │  Tags:                          │   │
│  │  │    desta petição..."       │  │  [👤 Silva] [Cível] [Petição]   │   │
│  │  │                            │  │  [+ Adicionar tag]              │   │
│  │  │   Page 5 of 23             │  │                                   │   │
│  │  │                            │  │  ───────────────────────         │   │
│  │  │                            │  │                                   │   │
│  │  │                            │  │  Citado em:                      │   │
│  │  │                            │  │  • Prescrição caso Silva         │   │
│  │  │                            │  │    (p. 5, 12) - Hoje             │   │
│  │  │                            │  │  • Análise contratual            │   │
│  │  │                            │  │    (p. 3) - Ontem                │   │
│  │  │                            │  │                                   │   │
│  │  │                            │  │  ───────────────────────         │   │
│  │  └────────────────────────────┘  │                                   │   │
│  │  [◄ Anterior] Pág 5 [Próxima ►] │  [📥 Baixar]  [🗑 Excluir]      │   │
│  │                                  │  [📤 Re-indexar]                 │   │
│  └──────────────────────────────────┴───────────────────────────────────┘   │
│                                                                              │
├──────────────────────────────────────────────────────────────────────────────┤
│ 💬 Chat    📄 Documentos    ⚙ Admin                                v1.0.0  │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 7. User Flows

### Flow 1: First-time Upload and Search (Ana, Paralegal)

```
START
  │
  ▼
[Login] ──→ Enter email + password
  │
  ▼
[Chat - Empty State] ──→ Ana sees "Como posso ajudar?"
  │
  │  Ana needs to upload documents first
  ▼
[Click "📄 Documentos" in bottom nav]
  │
  ▼
[Documents Screen]
  │
  ├──→ Drag files onto upload area
  │    OR click "Selecionar arquivos"
  │
  ▼
[Upload Modal appears]
  │
  ├──→ Files listed with progress bars
  ├──→ Ana adds metadata: Cliente = "Silva", Tipo = "Petição"
  ├──→ Clicks "Enviar Documentos"
  │
  ▼
[Documents Screen - files show "◌ Processando"]
  │
  │  (indexing runs in background, ~30sec-2min per doc)
  │
  ▼
[Status changes to "● Indexado"]
  │
  ├──→ Ana clicks "💬 Chat" in bottom nav
  │
  ▼
[Chat - Empty State]
  │
  ├──→ Ana types: "Qual o prazo do caso Silva?"
  │
  ▼
[Chat - Streaming Response]
  │
  ├──→ AI responds with citations to uploaded docs
  ├──→ Sources panel shows documents with page numbers
  │
  ▼
[Ana clicks citation [1] to verify source]
  │
  ├──→ Source card highlights in right panel
  ├──→ Ana clicks "Ver documento" to open full doc viewer
  │
  ▼
END (Ana has found and verified the answer)

Total steps: 8 (under 2 minutes for returning users)
```

### Flow 2: Research Session with Citations (Dra. Camila, Lawyer)

```
START
  │
  ▼
[Login] ──→ Dra. Camila enters credentials
  │
  ▼
[Chat Screen] ──→ Previous conversations visible in sidebar
  │
  ├──→ Clicks "+ Nova Conversa"
  │
  ▼
[Empty Chat]
  │
  ├──→ Types: "Preciso entender o entendimento do STJ sobre
  │    prescrição em ações de reparação civil nos últimos 5 anos"
  │
  ▼
[AI responds with structured analysis]
  │
  ├──→ Multiple citation cards appear in Sources panel
  ├──→ Each citation shows: document name, pages, relevance %
  │
  ▼
[Dra. Camila reviews citations]
  │
  ├──→ Hovers over [1] in AI text → source card pulses gold
  ├──→ Clicks "Ver documento" → opens document at cited page
  ├──→ Returns to chat
  │
  ▼
[Follow-up question]
  │
  ├──→ Types: "E quanto ao caso específico do cliente Silva,
  │    há alguma peculiaridade que afete esse prazo?"
  │
  ▼
[AI responds with more specific analysis]
  │
  ├──→ Sources panel updates with additional documents
  ├──→ AI notes: "⚠ Não encontrei informações sobre causas
  │    suspensivas. Recomendo verificar manualmente."
  │
  ▼
[Dra. Camila is satisfied with research]
  │
  ├──→ Conversation auto-saved with title
  ├──→ Can return to it later from sidebar
  │
  ▼
END

Key interactions: citation hover/click, follow-up questions,
transparency about AI limitations
```

### Flow 3: Export Response to Petition (Dr. Ricardo, Senior Lawyer)

```
START
  │
  ▼
[Chat Screen] ──→ Dr. Ricardo opens existing conversation
  │
  ├──→ Selects conversation "Análise contratual" from sidebar
  │
  ▼
[Previous conversation loads with full history]
  │
  ├──→ Reviews AI analysis with citations
  ├──→ Decides to use part of the response in a petition
  │
  ▼
[Clicks "📤 Exportar" below AI message]
  │
  ▼
[Export Options Modal]
  │
  ├──→ Options:
  │    ○ Copiar texto (plain text to clipboard)
  │    ○ Exportar como DOCX (with citations formatted)
  │    ○ Exportar como PDF
  │    ○ Copiar com referências (includes source list)
  │
  ├──→ Dr. Ricardo selects "Exportar como DOCX"
  │
  ▼
[DOCX downloads with:]
  │
  ├──→ AI response text formatted as legal prose
  ├──→ Citation footnotes with document names and page numbers
  ├──→ "Gerado por acervuz.ia em 12/04/2026" watermark/footer
  │
  ▼
[Dr. Ricardo opens DOCX in Word]
  │
  ├──→ Edits, adapts, and incorporates into petition
  │
  ▼
END

Key: Export preserves legal citation format, includes source traceability
```

### Flow 4: Telegram Quick Question

```
START
  │
  ▼
[Telegram App] ──→ Dra. Camila opens Acervus bot chat
  │
  ├──→ Types: "Qual o prazo para recurso no caso Santos?"
  │
  ▼
[Bot processes via Acervus API]
  │
  ├──→ Authentication: linked to Dra. Camila's account
  ├──→ Uses same RAG pipeline as web interface
  │
  ▼
[Bot responds in Telegram:]
  │
  │  "Com base nos documentos do caso Santos:
  │
  │   O prazo para interposição de recurso de
  │   apelação é de 15 dias úteis (art. 1.003, §5°, CPC).
  │
  │   📄 Fontes:
  │   - Sentença (p. 8)
  │   - Certidão de intimação (p. 1)
  │
  │   🔗 Ver conversa completa no Acervus"
  │
  ├──→ Link opens web interface with full conversation
  │    and source panel
  │
  ▼
END

Telegram specs:
- Simplified formatting (no rich UI, markdown only)
- Sources listed as text, not cards
- Deep link to web for full experience
- Same RBAC: only sees documents she has access to
- Character limit: splits long responses into multiple messages
```

---

## 8. Responsive Behavior

### 8.1 Desktop (1280px and above)

```
┌──────────────────────────────────────────────────────────┐
│ TOP BAR (full)                                           │
├──────────┬──────────────────────────────┬───────────────┤
│ LEFT     │ CONTENT                      │ RIGHT         │
│ SIDEBAR  │ (flexible)                   │ SIDEBAR       │
│ (280px)  │                              │ (320px)       │
│          │                              │               │
│ Always   │                              │ Always        │
│ visible  │                              │ visible       │
│          │                              │ (on chat)     │
└──────────┴──────────────────────────────┴───────────────┘
- All three columns visible simultaneously
- Full navigation in top bar
- Hover interactions enabled
```

### 8.2 Tablet (768px - 1279px)

```
┌──────────────────────────────────────────┐
│ TOP BAR (☰ hamburger + logo + actions)   │
├──────────────────────────────────────────┤
│                                          │
│ CONTENT (full width)                     │
│                                          │
│ Left sidebar: overlay on hamburger click │
│ Right sidebar: slide-in panel or         │
│   toggle button at bottom                │
│                                          │
│                                          │
├──────────────────────────────────────────┤
│ BOTTOM NAV (💬  📄  ⚙)                  │
└──────────────────────────────────────────┘

Behavior:
- Sidebars become overlays (slide in/out)
- Hamburger menu (☰) for left sidebar
- "Fontes" floating button to toggle right sidebar
- Chat input remains fixed at bottom
- Document grid: 2 columns
```

### 8.3 Mobile (below 768px)

```
┌────────────────────────┐
│ acervuz.ia    🟢  [CM] │
├────────────────────────┤
│                        │
│ SINGLE COLUMN          │
│ CONTENT                │
│                        │
│ Chat messages           │
│ full width             │
│                        │
│ Sources: inline below  │
│ each AI message        │
│ (collapsed by default, │
│ "Ver 3 fontes" toggle) │
│                        │
│                        │
│                        │
│                        │
├────────────────────────┤
│ 📎 │ Pergunte...  │ ➤ │
├────────────────────────┤
│ 💬    📄    ⚙         │
└────────────────────────┘

Key differences:
- No sidebars - single column only
- Sources panel becomes inline accordion below each AI message
- Bottom navigation for screen switching
- Chat input fixed above bottom nav
- Document cards: single column, full width
- Upload: full-screen modal
- Admin: stacked cards instead of tables
- Global search: full-screen overlay
```

### 8.4 Breakpoint Summary

| Breakpoint | Layout        | Sidebars      | Navigation    | Doc Grid |
|------------|---------------|---------------|---------------|----------|
| >= 1280px  | 3 columns     | Always visible| Top bar       | 3-4 cols |
| 768-1279px | 1 col + overlay| Slide-in     | Top + bottom  | 2 cols   |
| < 768px    | 1 column      | Inline/hidden | Bottom only   | 1 col    |

---

## 9. Animation & Interaction Specifications

### 9.1 Chat Message Streaming
```
Effect: Typewriter
- Characters appear one by one (or token by token from API)
- Cursor: blinking block (█), 530ms blink interval
- Speed: matches LLM token generation speed (no artificial delay)
- On complete: cursor disappears, action buttons fade in (200ms)
```

### 9.2 Citation Interactions
```
Hover on [1] in chat text:
- Citation marker: scale(1.1), color transitions to #8F6726
- Duration: 150ms ease-in-out
- Corresponding source card in right panel:
  - Border-left: transitions from #B8863A to #8F6726
  - Box-shadow: 0 0 0 2px rgba(200,162,74,0.3)
  - Subtle scale(1.02)
  - Duration: 200ms ease-out

Click on [1]:
- Smooth scroll to source card in right panel
- Card: 500ms gold pulse animation (opacity 1 → 0.6 → 1)
```

### 9.3 Document Upload
```
Drag enter:
- Upload area: border-color → #B8863A, bg → #FAF2DF
- Duration: 150ms

Upload progress:
- Progress bar: width animates from 0% to 100%
- Fill color: #B8863A
- Duration: matches actual upload/processing time
- On complete: brief green flash (#2F7D5B), 300ms

Status transition (processing → indexed):
- Badge: crossfade from yellow to green, 300ms
```

### 9.4 Page Transitions
```
Between screens (Chat → Documents → Admin):
- Content area: opacity 0 → 1, translateY(8px) → translateY(0)
- Duration: 200ms ease-out
- No transition on sidebars/navigation (instant)
```

### 9.5 Sidebar Interactions
```
Conversation card hover:
- bg: transparent → #F1EEE6
- Duration: 100ms

Mobile sidebar slide-in:
- Transform: translateX(-100%) → translateX(0)
- Duration: 250ms ease-out
- Backdrop: opacity 0 → 0.5, 200ms
```

### 9.6 Micro-interactions
```
Button hover:   bg-color transition, 150ms
Button active:  scale(0.98), 50ms
Focus ring:     box-shadow fade in, 100ms
Toast/alert:    slide in from top-right, 300ms, auto-dismiss 5s
Copy button:    icon changes to checkmark for 2s, then reverts
Like/dislike:   fill animation, 200ms
```

---

## 10. Accessibility Specifications

### 10.1 Color Contrast Compliance

| Element                  | Foreground | Background | Ratio  | Level |
|--------------------------|-----------|------------|--------|-------|
| Body text                | #17233D   | #FFFFFF    | 16.4:1 | AAA   |
| Secondary text           | #4A5468   | #FFFFFF    | 9.6:1  | AAA   |
| Placeholder text         | #8A93A3   | #FFFFFF    | 4.7:1  | AA    |
| Timestamp text           | #8A93A3   | #F4F1EA    | 4.5:1  | AA    |
| Button text on primary   | #FFFFFF   | #17233D    | 14.2:1 | AAA   |
| Nav text on primary      | #FFFFFF   | #17233D    | 14.2:1 | AAA   |
| Accent on white          | #B8863A   | #FFFFFF    | 3.2:1  | AA-lg |
| Primary on accent bg     | #17233D   | #B8863A    | 4.5:1  | AA    |
| Error text               | #B23A3A   | #FFFFFF    | 4.6:1  | AA    |
| Success text             | #2F7D5B   | #FFFFFF    | 4.6:1  | AA    |
| AI message text          | #17233D   | #F4F1EA    | 15.5:1 | AAA   |
| User message text        | #FFFFFF   | #17233D    | 14.2:1 | AAA   |

### 10.2 Keyboard Navigation

```
Tab order (Chat screen):
1. Skip to content link (hidden until focused)
2. Top bar: logo (home), search, status, notifications, profile
3. Left sidebar: new conversation button, search, conversation list
4. Chat area: message history (read-only), chat input, send button
5. Right sidebar: source cards (each focusable)
6. Bottom nav (if visible)

Shortcuts:
- Ctrl+K / Cmd+K:  Global search
- Ctrl+N / Cmd+N:  New conversation
- Enter:           Send message (in chat input)
- Shift+Enter:     New line (in chat input)
- Escape:          Close modals, deselect
- Tab:             Move focus forward
- Shift+Tab:       Move focus backward
- Arrow Up/Down:   Navigate conversation list
```

### 10.3 ARIA Landmarks

```html
<header role="banner">           <!-- Top bar -->
<nav role="navigation">          <!-- Left sidebar conversation list -->
<main role="main">               <!-- Chat area / content area -->
<aside role="complementary">     <!-- Right sidebar sources panel -->
<footer role="contentinfo">      <!-- Bottom nav / status bar -->

<!-- Chat-specific -->
<div role="log" aria-live="polite" aria-label="Mensagens do chat">
<div role="status" aria-live="polite">  <!-- Streaming indicator -->
<div role="alert">                       <!-- Error messages -->
```

### 10.4 Screen Reader Considerations

- AI messages: Announced as "Resposta do Acervus: [message text]"
- Citations: Announced as "Citação [number]: [document name], página [page]"
- Status changes: Use aria-live="polite" for non-urgent, "assertive" for errors
- Document upload progress: aria-valuenow, aria-valuemin, aria-valuemax
- System status: aria-live="polite" region, updates announced

### 10.5 Focus Indicators

```css
/* All interactive elements */
:focus-visible {
  outline: 2px solid #17233D;
  outline-offset: 2px;
  border-radius: inherit;
}

/* On dark backgrounds (top bar) */
.dark-bg :focus-visible {
  outline-color: #FFFFFF;
}

/* Skip link */
.skip-link {
  position: absolute;
  top: -100px;
  left: 16px;
  z-index: 100;
  padding: 8px 16px;
  bg: #17233D;
  color: #FFFFFF;
  border-radius: 8px;
}
.skip-link:focus {
  top: 8px;
}
```

### 10.6 Motion and Reduced Motion

```css
@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
  /* Streaming: show complete text instead of typewriter */
  /* Progress bars: instant fill instead of animation */
}
```

---

## 11. Iconography

Use a consistent icon library. Recommended: **Lucide Icons** (open source, clean, matches Inter font aesthetic).

| Action              | Icon Name       | Context                    |
|---------------------|-----------------|----------------------------|
| New conversation    | plus            | Sidebar button             |
| Send message        | send            | Chat input                 |
| Attach file         | paperclip       | Chat input                 |
| Search              | search          | Top bar, filters           |
| Copy                | copy            | Message actions            |
| Export              | download        | Message actions            |
| Like/Dislike        | thumbs-up/down  | Message feedback           |
| Document            | file-text       | Document cards             |
| Upload              | upload          | Documents screen           |
| Delete              | trash-2         | Destructive actions        |
| Edit                | pencil          | Edit metadata              |
| Settings            | settings        | Admin                      |
| User                | user            | Profile, user management   |
| Status online       | circle (filled) | Green dot                  |
| Status warning      | circle (filled) | Yellow dot                 |
| Status offline      | circle (filled) | Red dot                    |
| Close               | x               | Modals, tags               |
| Back                | arrow-left      | Navigation                 |
| Filter              | filter          | Document filters           |
| Grid view           | grid            | Document layout toggle     |
| List view           | list            | Document layout toggle     |
| Notification        | bell            | Top bar                    |
| Chevron             | chevron-down    | Dropdowns, accordions      |

Icon sizes: 16px (inline), 20px (buttons md), 24px (buttons lg, navigation)

---

## 12. Implementation Notes

### 12.1 Recommended Tech Stack (Frontend)
- **Framework:** Next.js 14+ (App Router) or React + Vite
- **Styling:** Tailwind CSS 3.4+ with custom design tokens
- **Components:** Shadcn/ui (built on Radix primitives) -- excellent accessibility
- **Icons:** Lucide React
- **Animations:** Framer Motion (for streaming, transitions)
- **Chat:** Custom implementation or Vercel AI SDK for streaming

### 12.2 CSS Custom Properties Setup
```css
:root {
  /* Paste all tokens from Section 2.1 */
  /* Paste all typography from Section 3 */
  /* Paste all spacing from Section 4 */
}

@media (prefers-color-scheme: dark) {
  :root {
    /* Paste dark mode tokens from Section 2.3 */
  }
}
```

### 12.3 Tailwind Config Extensions
```js
// tailwind.config.js
module.exports = {
  theme: {
    extend: {
      colors: {
        primary: { DEFAULT: '#17233D', light: '#2A3852', dark: '#0D1629' },
        accent:  { DEFAULT: '#B8863A', light: '#D4A24C', dark: '#8F6726' },
        citation: '#B8863A',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
      },
      width: {
        'sidebar-left': '280px',
        'sidebar-right': '320px',
      },
      maxWidth: {
        'content': '1280px',
        'chat-message': '680px',
      },
    },
  },
}
```

---

## Appendix A: Component State Matrix

| Component          | Default | Hover  | Active | Focus  | Disabled | Loading | Error  |
|--------------------|---------|--------|--------|--------|----------|---------|--------|
| Primary Button     | ✓       | ✓      | ✓      | ✓      | ✓        | ✓       | -      |
| Secondary Button   | ✓       | ✓      | ✓      | ✓      | ✓        | -       | -      |
| Text Input         | ✓       | ✓      | -      | ✓      | ✓        | -       | ✓      |
| Chat Input         | ✓       | -      | -      | ✓      | ✓        | -       | -      |
| Document Card      | ✓       | ✓      | ✓      | ✓      | -        | ✓       | ✓      |
| Citation Card      | ✓       | ✓      | ✓      | ✓      | -        | -       | -      |
| Conversation Card  | ✓       | ✓      | ✓      | ✓      | -        | -       | -      |
| Badge              | ✓       | -      | -      | -      | -        | -       | -      |
| Status Indicator   | ✓       | ✓      | -      | -      | -        | -       | -      |
| Send Button        | ✓       | ✓      | ✓      | ✓      | ✓        | ✓       | -      |

---

## Appendix B: Design Checklist for Developers

- [ ] All interactive elements have min 44x44px touch target
- [ ] All text passes WCAG AA contrast (see Section 10.1)
- [ ] Focus indicators visible on all interactive elements
- [ ] Skip navigation link present on every page
- [ ] ARIA landmarks on all major sections
- [ ] Chat streaming works with reduced motion preference
- [ ] Error states defined for all inputs
- [ ] Loading states defined for all async operations
- [ ] Empty states defined for all lists (conversations, documents, sources)
- [ ] System status visible on every screen
- [ ] Citations are clickable and highlight corresponding source
- [ ] Export preserves citation formatting
- [ ] All modals are keyboard dismissible (Escape)
- [ ] All Portuguese text uses proper locale (pt-BR)
- [ ] Responsive layout tested at 320px, 768px, 1024px, 1280px, 1440px
