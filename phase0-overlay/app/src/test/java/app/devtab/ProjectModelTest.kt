package app.devtab

import app.devtab.data.Item
import app.devtab.data.Kind
import app.devtab.data.Project
import app.devtab.data.Widget
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class ProjectModelTest {
    @Test
    fun newProjectKeepsFourDigitCodeAndMode() {
        val personal = Project("Notes", "0000", false)
        val shared = Project("App", "7041", true)
        assertEquals(4, personal.pin.length)
        assertEquals("0000", personal.pin)
        assertFalse(personal.multi)
        assertTrue(shared.multi)
    }

    @Test
    fun widgetShowsKindItemsOrExplicitSelection() {
        val project = Project("App", "7041", false)
        val code = Item(1, Kind.File, "main.kt", "fun main() {}")
        val note = Item(2, Kind.Note, "Plan", "Ship it")
        project.items.add(code)
        project.items.add(note)

        val byKind = Widget("file", Kind.File, "Files", "الملفات", "code", 3)
        assertEquals(listOf(code), project.itemsIn(byKind))

        byKind.ids = setOf(2)
        assertEquals(listOf(note), project.itemsIn(byKind))
    }
}
