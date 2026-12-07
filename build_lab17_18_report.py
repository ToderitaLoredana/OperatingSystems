from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "reports" / "labs17-18"
ASSETS = OUT / "assets"
DOCX = OUT / "Labs17-18_Report_Tacu_Loredana_FAF-242.docx"


def set_font(run, name="Arial", size=11, bold=False, italic=False, color="000000"):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)
    fonts = run._element.get_or_add_rPr().get_or_add_rFonts()
    fonts.set(qn("w:ascii"), name)
    fonts.set(qn("w:hAnsi"), name)


def shade(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = tcpr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tcpr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=110, start=120, bottom=110, end=120):
    tcpr = cell._tc.get_or_add_tcPr()
    tc_mar = tcpr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tcpr.append(tc_mar)
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def table_borders(table, color="D9D9D9", size="6"):
    tblpr = table._tbl.tblPr
    borders = tblpr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tblpr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), size)
        node.set(qn("w:color"), color)


def prevent_row_split(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def repeat_header(row):
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    row._tr.get_or_add_trPr().append(header)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


def configure_document(doc):
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.0)
    section.different_first_page_header_footer = True
    add_page_number(section.footer.paragraphs[0])

    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.line_spacing = 1.08

    title = doc.styles["Title"]
    title.font.name = "Arial"
    title.font.size = Pt(20)
    title.font.bold = True
    title.font.color.rgb = RGBColor(0, 0, 0)
    title_ppr = title._element.get_or_add_pPr()
    border = title_ppr.find(qn("w:pBdr"))
    if border is not None:
        title_ppr.remove(border)

    for level, size in ((1, 15), (2, 13), (3, 11.5)):
        style = doc.styles[f"Heading {level}"]
        style.font.name = "Arial"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.keep_with_next = True

    caption = doc.styles["Caption"]
    caption.font.name = "Arial"
    caption.font.size = Pt(9)
    caption.font.italic = True
    caption.font.color.rgb = RGBColor(0, 0, 0)

    doc.core_properties.title = "Laboratory Works 17 and 18 Threads and User Level Switching"
    doc.core_properties.author = "Tacu Loredana"
    doc.core_properties.subject = "Operating Systems"


def add_cover(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    p.add_run().add_picture(str(ROOT / "report_assets" / "utm_logo.png"), width=Inches(0.9))

    for text in (
        "MINISTRY OF EDUCATION AND RESEARCH OF THE REPUBLIC OF MOLDOVA",
        "Technical University of Moldova",
        "Faculty of Computers Informatics and Microelectronics",
        "Department of Software Engineering and Automation",
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(1)
        set_font(p.add_run(text), size=10.5, bold=True)

    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph(style="Title")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("REPORT")

    for text, size, bold, italic in (
        ("Laboratory Works No 17 and No 18", 14, True, False),
        ("Threads Share Memory and Race", 13, True, False),
        ("A User Level Thread Switch", 13, True, False),
        ("Operating Systems", 12, False, True),
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        set_font(p.add_run(text), size=size, bold=bold, italic=italic)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_font(p.add_run("Student:\nTacu Loredana\nFAF-242"), size=11, bold=True)
    p.paragraph_format.space_after = Pt(14)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_font(p.add_run("Checked by:\nReițman Patricia,\nUniversitary Assistant"), size=11, bold=True)

    for _ in range(4):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p.add_run("Chișinău 2026"), size=11, bold=True)
    doc.add_page_break()


def add_heading(doc, text, level=1, page_break=False):
    paragraph = doc.add_paragraph(text, style=f"Heading {level}")
    paragraph.paragraph_format.page_break_before = page_break
    return paragraph


def add_body(doc, text, bold_lead=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_lead:
        set_font(p.add_run(bold_lead), bold=True)
    set_font(p.add_run(text))
    return p


def add_commands(doc, lines):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.right_indent = Cm(0.4)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.keep_together = True
    p.paragraph_format.keep_with_next = True
    for index, line in enumerate(lines):
        run = p.add_run(("\n" if index else "") + line)
        set_font(run, name="Courier New", size=9.3)


def add_figure(doc, filename, caption, width=None, height=None):
    path = ASSETS / filename
    if not path.is_file():
        raise FileNotFoundError(path)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    kwargs = {}
    if width is not None:
        kwargs["width"] = Inches(width)
    if height is not None:
        kwargs["height"] = Inches(height)
    p.add_run().add_picture(str(path), **kwargs)
    cap = doc.add_paragraph(caption, style="Caption")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    return cap


def add_table(doc, headers, rows, widths=None, center_columns=()):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table_borders(table)
    header = table.rows[0]
    repeat_header(header)
    for index, text in enumerate(headers):
        cell = header.cells[index]
        shade(cell, "404040")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(p.add_run(text), size=9.4, bold=True, color="FFFFFF")
        if widths:
            cell.width = Cm(widths[index])
    for row_index, row_data in enumerate(rows):
        row = table.add_row()
        prevent_row_split(row)
        for index, text in enumerate(row_data):
            cell = row.cells[index]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell)
            if row_index % 2:
                shade(cell, "F5F5F5")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if index in center_columns else WD_ALIGN_PARAGRAPH.LEFT
            set_font(p.add_run(str(text)), size=9.2)
            if widths:
                cell.width = Cm(widths[index])
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(1)
    return table


def add_code_appendix(doc, title, path):
    add_heading(doc, title, level=1, page_break=True)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    for index, line in enumerate(path.read_text().splitlines()):
        run = p.add_run(("\n" if index else "") + line)
        set_font(run, name="Courier New", size=7.8)


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    doc = Document()
    configure_document(doc)
    add_cover(doc)

    add_heading(doc, "1 Purpose of the Laboratory Works")
    add_body(doc, "Laboratory Work No 17 examines how threads in one Linux process share global memory and how unsynchronized read modify write operations lose updates. Laboratory Work No 18 implements a cooperative user level thread library inside xv6 by creating a saved register context, assigning a separate stack to each thread, and switching between contexts without changing the kernel.")

    add_heading(doc, "2 Objectives")
    objectives = (
        "Compile and execute a POSIX threads program that modifies one shared counter.",
        "Measure lost updates across repeated two thread executions.",
        "Increase the program to four threads and evaluate how additional contention changes the loss.",
        "Explain counter increment as separate read add and write steps and propose mutual exclusion as a correction.",
        "Define the RISC V callee saved context required by a user level thread.",
        "Initialize a new thread with an entry address and a private stack.",
        "Save and restore registers in assembly and validate cooperative round robin scheduling in xv6.",
    )
    for item in objectives:
        p = doc.add_paragraph(style="List Number")
        set_font(p.add_run(item))

    add_heading(doc, "3 Theoretical Background")
    add_body(doc, "Threads within a process have separate stacks, program counters, and register state, but they share the same code, heap, and global variables. This makes communication inexpensive because one thread can directly observe values written by another. The same property also creates data races when multiple threads update shared state without synchronization.")
    add_body(doc, "The C expression counter++ is not one indivisible operation. A processor loads the current value, adds one in a register, and stores the result. If two threads load the same old value before either store becomes visible, both calculate the same new value and one logical increment disappears. A mutex prevents this by making the complete read add write sequence a critical section.")
    add_body(doc, "A cooperative user level thread switch changes execution contexts without a kernel scheduling operation. On RISC V, the switching routine preserves ra, sp, and registers s0 through s11. The stack pointer selects the thread's private stack. The return address identifies where execution continues when the assembly routine executes ret. For a new thread, ra initially contains the address of its entry function.")

    add_heading(doc, "4 Laboratory Work No 17 Threads Share Memory and Race", page_break=True)
    add_heading(doc, "4.1 Two Thread Race", level=2)
    add_commands(doc, [
        "gcc -O0 -Wall -Wextra -pthread -o fire_two src/fire_two.c",
        "./fire_two",
        "./fire_two",
        "./fire_two",
    ])
    add_figure(doc, "lab17_two_threads.png", "Figure 1 - Three executions of the two thread shared counter", width=6.15)
    add_table(doc, ["Run", "Expected", "Observed", "Lost updates"], [
        ("1", "2,000,000", "1,269,982", "730,018"),
        ("2", "2,000,000", "1,099,438", "900,562"),
        ("3", "2,000,000", "1,041,549", "958,451"),
    ], widths=[2.0, 4.2, 4.2, 4.2], center_columns=(0, 1, 2, 3))
    add_body(doc, "All three final values were below 2,000,000 and differed from one another. The average observed value was approximately 1,136,990, so the average loss was approximately 863,010 increments, or 43.2 percent of the expected result. The changing result confirms that scheduling and instruction interleaving are nondeterministic.", "Observation. ")

    add_heading(doc, "4.2 Shared Memory and the Lost Update", level=2)
    add_body(doc, "A thread can see a nonzero counter at startup only if another thread has already modified the same global object. This proves that the worker threads use the same process memory rather than private copies. In the captured two thread runs both startup messages happened before an increment became visible, while the four thread experiment recorded later threads starting with nonzero values.", "Shared memory observation. ")
    add_body(doc, "The final value is too small because two threads can both read a value x, independently calculate x plus one, and both store the same result. Two requested increments then advance the counter only once. Different interleavings create a different number of these collisions on each execution.", "Race observation. ")

    add_heading(doc, "4.3 Four Thread Scaling", level=2)
    add_commands(doc, [
        "gcc -O0 -Wall -Wextra -pthread -o fire src/fire.c",
        "./fire",
        "./fire",
        "./fire",
    ])
    add_figure(doc, "lab17_four_threads.png", "Figure 2 - Three executions after increasing the program to four threads", width=5.72)
    add_table(doc, ["Run", "Expected", "Observed", "Lost updates"], [
        ("1", "4,000,000", "1,349,089", "2,650,911"),
        ("2", "4,000,000", "1,739,784", "2,260,216"),
        ("3", "4,000,000", "1,410,887", "2,589,113"),
    ], widths=[2.0, 4.2, 4.2, 4.2], center_columns=(0, 1, 2, 3))
    add_body(doc, "With four workers, the average result was 1,499,920 and the average loss was 2,500,080 increments, or 62.5 percent of the expected total. The increased contention created more overlapping read modify write sequences. The startup values 623, 3,372, 1,483, and 7,329 also directly demonstrate that later threads observed updates to the shared global variable.", "Observation. ")
    add_body(doc, "A mutex around counter++ would stop lost updates by allowing only one thread at a time to execute the complete read add write sequence.", "Proposed correction. ")

    add_heading(doc, "4.4 Laboratory Work No 17 Results", level=2)
    add_body(doc, "The experiment demonstrated both the benefit and danger of shared thread memory. Direct visibility made communication immediate, but the unprotected counter produced incorrect and nondeterministic results. Increasing the worker count made the lost update problem more severe, while mutual exclusion provides the appropriate correction.")

    add_heading(doc, "5 Laboratory Work No 18 A User Level Thread Switch")
    add_heading(doc, "5.1 Implementation Structure", level=2)
    add_body(doc, "The implementation adds a context to each thread, prepares new contexts in thread_create, selects runnable threads in thread_schedule, and transfers control in thread_switch. No xv6 kernel source file is changed for the user level scheduler.")
    add_table(doc, ["File or function", "Implemented element", "Purpose"], [
        ("user/uthread.c", "context with ra, sp, and s0 through s11", "Stores the callee saved state"),
        ("thread_create", "ra set to func and sp set to stack top", "Defines the first instruction and private stack"),
        ("thread_schedule", "round robin state transition and switch call", "Selects and activates the next runnable thread"),
        ("user/uthread_switch.S", "fourteen stores and fourteen loads", "Moves between saved execution contexts"),
        ("Makefile", "uthread program and special link rule", "Builds the C and assembly objects together"),
    ], widths=[4.4, 6.4, 5.4])

    add_heading(doc, "5.2 Register Context and Thread Creation", level=2)
    add_body(doc, "The context layout assigns offsets 0 and 8 to ra and sp, followed by s0 through s11 at eight byte intervals ending at offset 104. The assembly layout exactly matches the C structure, which is essential because the switch routine accesses fields by fixed offsets.")
    add_commands(doc, [
        "t->ctx.ra = (uint64)func;",
        "t->ctx.sp = (uint64)t->stack + STACK_SIZE;",
        "thread_switch(&old->ctx, &next_thread->ctx);",
    ])
    add_body(doc, "The initial stack pointer points one byte beyond the allocated stack array because RISC V stacks grow toward lower addresses. The array is aligned to sixteen bytes to preserve the calling convention. Global initialization clears all saved registers, so a new thread needs only the entry address and stack pointer before its first switch.")

    add_heading(doc, "5.3 Building and Booting xv6", level=2)
    add_commands(doc, [
        "make clean",
        "make qemu",
    ])
    add_figure(doc, "lab18_build_boot.png", "Figure 3 - Successful RISC V build and xv6 boot with uthread included", height=6.75)
    add_body(doc, "The build used riscv64-unknown-elf-gcc and created user/_uthread before generating fs.img. QEMU then booted the xv6 kernel and started the shell, confirming that the C source, assembly source, and Makefile rule compiled and linked successfully.", "Observation. ")

    add_heading(doc, "5.4 Cooperative Round Robin Switching", level=2, page_break=True)
    add_commands(doc, ["$ uthread"])
    add_figure(doc, "lab18_uthread_start.png", "Figure 4 - All three threads start and take turns from zero", width=5.85)
    add_body(doc, "Threads a, b, and c each set a started flag and yield until all three flags are visible. The output then follows the repeating order c, a, b. Every thread voluntarily calls thread_yield after printing and incrementing its private counter, allowing the scheduler to select the next runnable context.", "Observation. ")

    add_heading(doc, "5.5 Completion of All Threads", level=2)
    add_figure(doc, "lab18_uthread_end.png", "Figure 5 - All threads reach 99 and exit after one hundred iterations", height=6.45)
    add_body(doc, "Each worker printed values 0 through 99 and reported an exit count of 100. After setting the final thread state to FREE, thread_schedule correctly found no remaining RUNNABLE entry and printed its diagnostic. This output validates stack separation, preserved register state, state transitions, and repeated context restoration.", "Observation. ")

    add_heading(doc, "5.6 What thread switch Saves and Loads", level=2)
    add_body(doc, "thread_switch stores the old thread's ra, sp, and s0 through s11 in old->ctx, then loads the same registers from new->ctx. The stack pointer selects the other thread's private call stack, while the saved registers preserve values required to survive a function call. Loading ra is what changes the continuation: ret jumps to the address in ra, so an existing thread resumes immediately after its earlier thread_switch call. For a new thread, thread_create placed the entry function in ra, so the first ret begins that function.", "Observe answer. ")

    add_heading(doc, "5.7 Laboratory Work No 18 Results", level=2)
    add_body(doc, "The user level library created three independent execution contexts and switched between them without kernel scheduler changes. The completed output showed deterministic cooperative interleaving and correct termination, demonstrating the same save and restore principle used by a kernel context switch at a smaller scope.")

    add_heading(doc, "6 Comparison of the Two Experiments")
    add_table(doc, ["Aspect", "Laboratory Work No 17", "Laboratory Work No 18"], [
        ("Platform", "Host POSIX threads", "xv6 RISC V user space"),
        ("Scheduling", "Preemptive and nondeterministic", "Cooperative round robin"),
        ("Shared state", "One global counter", "Thread table and started flags"),
        ("Failure or risk", "Lost updates from a data race", "Incorrect continuation if context is incomplete"),
        ("Key mechanism", "Mutex proposed for mutual exclusion", "Explicit register save and restore"),
        ("Observed result", "Variable incorrect totals", "Stable c a b interleaving to 99"),
    ], widths=[3.4, 6.2, 6.2])
    add_body(doc, "Both experiments depend on the distinction between shared process memory and per-thread execution state. Lab 17 exposes the danger of unsynchronized access to shared memory. Lab 18 deliberately preserves each thread's private stack and registers while allowing all threads to communicate through shared globals.")

    add_heading(doc, "7 Testing and Validation")
    add_body(doc, "The Linux sources were compiled with -Wall and -Wextra and executed three times in each configuration. All two-thread runs were below 2,000,000, all four-thread runs were below 4,000,000, and the additional contention increased the average percentage of lost updates from 43.2 percent to 62.5 percent.")
    add_body(doc, "The xv6 tree compiled with the RISC V GNU toolchain, generated the uthread binary, created the file-system image, and booted under qemu-system-riscv64. Runtime validation confirmed all three start messages, round robin counting from 0 through 99, three exit counts of 100, and the expected no-runnable-threads diagnostic.")
    add_body(doc, "Automated repository checks compiled both Linux variants, executed them, and verified the Lab 18 installer against an isolated xv6 fixture. The focused Lab 17 and Lab 18 suite completed four tests without failures. The broader repository suite ran twenty tests without failures, with three platform-specific tests skipped on macOS.")

    add_heading(doc, "8 Conclusion and Critical Analysis")
    add_body(doc, "Laboratory Work No 17 showed that shared memory alone does not make concurrent updates correct. The counter race lost a substantial fraction of the requested increments, and the loss increased when the number of competing threads doubled. The results match the read add write explanation and justify protecting the operation with a mutex.")
    add_body(doc, "Laboratory Work No 18 showed what must remain private when execution moves between threads. The switch saved the continuation address, stack pointer, and callee saved registers, while the scheduler maintained RUNNABLE, RUNNING, and FREE states. Correct initialization of ra and sp allowed a new thread to enter its function on its own stack.")
    add_body(doc, "Together, the laboratories connect two views of concurrency. Threads intentionally share application data, but each requires an independent execution context. Correct concurrent systems therefore need both synchronization for shared state and precise context preservation for scheduling.")

    add_heading(doc, "9 References")
    references = (
        "Operating Systems Laboratory Work No 17 Threads Share Memory and Race FCIM FAF UTM 2026",
        "Operating Systems Laboratory Work No 18 Build a User Level Thread Switch FCIM FAF UTM 2026",
        "MIT PDOS xv6 RISC V source tree https://github.com/mit-pdos/xv6-riscv",
        "RISC V Application Binary Interface Procedure Calling Convention",
    )
    for index, reference in enumerate(references, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.6)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        set_font(p.add_run(f"{index}. {reference}"), size=10)

    add_code_appendix(doc, "Appendix A Four Thread Linux Program", ROOT / "labs/lab17/src/fire.c")
    add_code_appendix(doc, "Appendix B User Thread Switch Assembly", ROOT / "labs/lab18/user/uthread_switch.S")

    add_heading(doc, "Appendix C Commands Used for Validation", page_break=True)
    add_commands(doc, [
        "# Laboratory Work No 17",
        "gcc -O0 -Wall -Wextra -pthread -o fire_two src/fire_two.c",
        "./fire_two; ./fire_two; ./fire_two",
        "gcc -O0 -Wall -Wextra -pthread -o fire src/fire.c",
        "./fire; ./fire; ./fire",
        "",
        "# Laboratory Work No 18",
        "python3 labs/lab18/apply_lab18.py ../xv6-riscv",
        "cd ../xv6-riscv",
        "make clean",
        "make qemu",
        "$ uthread",
    ])

    doc.save(DOCX)
    print(DOCX)


if __name__ == "__main__":
    build()
