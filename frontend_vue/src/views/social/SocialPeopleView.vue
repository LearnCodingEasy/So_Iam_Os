<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useConfirm } from 'primevue/useconfirm'
import { useToast } from 'primevue/usetoast'
import Button from 'primevue/button'
import Column from 'primevue/column'
import DataTable from 'primevue/datatable'
import Dialog from 'primevue/dialog'
import Drawer from 'primevue/drawer'
import InputText from 'primevue/inputtext'
import Select from 'primevue/select'
import Tag from 'primevue/tag'
import Textarea from 'primevue/textarea'
import PageHeader from '@/components/ui/PageHeader.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import StatTile from '@/components/ui/StatTile.vue'
import SocialTabs from '@/components/social/SocialTabs.vue'
import { usePeopleStore } from '@/stores/social/peopleStore'
import { parseApiError } from '@/services/Social/people'

const store = usePeopleStore()
const toast = useToast()
const confirm = useConfirm()

const PLATFORM_LABELS = {
  linkedin: 'LinkedIn',
  x: 'X (Twitter)',
  facebook: 'Facebook',
  instagram: 'Instagram',
  youtube: 'YouTube',
  tiktok: 'TikTok',
  github: 'GitHub',
  website: 'Website / blog',
  other: 'Other',
}
const platformLabel = (value) => PLATFORM_LABELS[value] || value
const platformChoices = Object.entries(PLATFORM_LABELS).map(([value, label]) => ({ value, label }))

/* ---------- list + filters ---------- */
const searchText = ref('')
let searchTimer = null
watch(searchText, (value) => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => store.setFilter('search', value.trim()).catch(() => {}), 300)
})
onBeforeUnmount(() => clearTimeout(searchTimer))
onMounted(() => store.loadAll())

const platformOptions = computed(() =>
  store.facets.platforms.map((v) => ({ value: v, label: platformLabel(v) })),
)
const industryOptions = computed(() => store.facets.industries)
const tagOptions = computed(() => store.facets.tags)
const showingArchived = computed(() => store.filters.archived === 'only')
const currentSection = computed(() =>
  store.categories.find((c) => String(c.id) === String(store.filters.category)),
)

const railActive = computed(() => {
  if (showingArchived.value) return 'archived'
  return store.filters.category === '' ? 'all' : String(store.filters.category)
})
const pick = (key) => {
  const patch =
    key === 'archived'
      ? { archived: 'only', category: '' }
      : { archived: '', category: key === 'all' ? '' : key }
  return store.setFilters(patch).catch(() => {})
}
const setSelect = (key, value) => store.setFilter(key, value || '').catch(() => {})
function clearFilters() {
  searchText.value = ''
  store.resetFilters().catch(() => {})
}
const isFirstLoad = computed(() => store.loading && !store.people.length && !store.facets.total)
const resultsLabel = computed(() => {
  const n = store.people.length
  const total = store.facets.total
  if (showingArchived.value) return `${n} archived ${n === 1 ? 'person' : 'people'}`
  return `Showing ${n} of ${total} ${total === 1 ? 'person' : 'people'}`
})

/* ---------- person editor ---------- */
const editor = reactive({ open: false, id: null, form: {}, tagsText: '', errors: {}, message: '' })
const blankForm = (category = null) => ({
  name: '',
  platform: '',
  profile_url: '',
  industry: '',
  notes: '',
  category,
})
function openCreate(category = null) {
  Object.assign(editor, {
    open: true,
    id: null,
    form: blankForm(category),
    tagsText: '',
    errors: {},
    message: '',
  })
}
function openEdit(person) {
  Object.assign(editor, {
    open: true,
    id: person.id,
    errors: {},
    message: '',
    tagsText: (person.tags || []).join(', '),
    form: {
      name: person.name,
      platform: person.platform,
      profile_url: person.profile_url,
      industry: person.industry,
      notes: person.notes,
      category: person.category,
    },
  })
  detail.value = null
}
async function submitPerson() {
  editor.errors = {}
  editor.message = ''
  if (!editor.form.name.trim()) {
    editor.errors = { name: 'Enter a name.' }
    return
  }
  const payload = {
    ...editor.form,
    name: editor.form.name.trim(),
    platform: editor.form.platform || '',
    profile_url: (editor.form.profile_url || '').trim(),
    tags: editor.tagsText
      .split(',')
      .map((t) => t.trim())
      .filter(Boolean),
  }
  try {
    await store.savePerson(editor.id, payload)
    editor.open = false
    toast.add({
      severity: 'success',
      summary: editor.id ? 'Person updated' : 'Person added',
      detail: payload.name,
      life: 3000,
    })
  } catch (cause) {
    const { fields, message } = parseApiError(cause)
    editor.errors = fields
    editor.message = message || 'Please fix the highlighted fields.'
  }
}

/* ---------- details drawer ---------- */
const detail = ref(null)
const drawerOpen = computed({
  get: () => !!detail.value,
  set: (v) => {
    if (!v) detail.value = null
  },
})
const safeUrl = (url) => (/^https?:\/\//i.test(url || '') ? url : '')

async function runAction(fn, success, failure) {
  try {
    await fn()
    detail.value = null
    toast.add({ severity: 'success', summary: success, life: 3000 })
  } catch (cause) {
    toast.add({
      severity: 'error',
      summary: failure,
      detail: parseApiError(cause).message,
      life: 5000,
    })
  }
}
function archive(person) {
  confirm.require({
    header: 'Archive person',
    icon: 'pi pi-inbox',
    acceptLabel: 'Archive',
    rejectLabel: 'Cancel',
    message: `Archive ${person.name}? You can restore them later from the Archived list.`,
    accept: () =>
      runAction(() => store.archivePerson(person.id), 'Person archived', 'Could not archive'),
  })
}
const restore = (person) =>
  runAction(() => store.restorePerson(person.id), 'Person restored', 'Could not restore')
function removeForever(person) {
  confirm.require({
    header: 'Delete permanently',
    icon: 'pi pi-exclamation-triangle',
    acceptLabel: 'Delete',
    rejectLabel: 'Cancel',
    acceptClass: 'p-button-danger',
    message: `Permanently delete ${person.name}? This cannot be undone.`,
    accept: () =>
      runAction(() => store.removePerson(person.id), 'Person deleted', 'Could not delete'),
  })
}

/* ---------- sections ---------- */
const sectionDialog = reactive({ open: false, id: null, name: '', errors: {}, message: '' })
function openSection(category = null) {
  Object.assign(sectionDialog, {
    open: true,
    id: category?.id ?? null,
    name: category?.name ?? '',
    errors: {},
    message: '',
  })
}
async function submitSection() {
  sectionDialog.errors = {}
  sectionDialog.message = ''
  if (!sectionDialog.name.trim()) {
    sectionDialog.errors = { name: 'Enter a section name.' }
    return
  }
  try {
    await store.saveCategory(sectionDialog.id, { name: sectionDialog.name.trim() })
    sectionDialog.open = false
    toast.add({
      severity: 'success',
      summary: sectionDialog.id ? 'Section renamed' : 'Section created',
      life: 3000,
    })
  } catch (cause) {
    const { fields, message } = parseApiError(cause)
    sectionDialog.errors = fields
    sectionDialog.message = message
  }
}
function archiveSection(category) {
  const n = category.people_count
  confirm.require({
    header: 'Archive section',
    icon: 'pi pi-inbox',
    acceptLabel: 'Archive section',
    rejectLabel: 'Cancel',
    message: n
      ? `${n} ${n === 1 ? 'person' : 'people'} in "${category.name}" will move to Uncategorized. Nobody is deleted.`
      : `Archive the empty section "${category.name}"?`,
    accept: async () => {
      try {
        await store.archiveCategory(category.id)
        toast.add({ severity: 'success', summary: 'Section archived', life: 3000 })
      } catch (cause) {
        toast.add({
          severity: 'error',
          summary: 'Could not archive section',
          detail: parseApiError(cause).message,
          life: 5000,
        })
      }
    },
  })
}
const sectionOptions = computed(() => store.categories.map((c) => ({ value: c.id, label: c.name })))
</script>

<template>
  <div class="people-page">
    <PageHeader
      eyebrow="Social"
      title="My people"
      description="Keep track of the people and profiles that matter to you, organised into your own sections. Links are saved as references only — nothing is connected to those platforms."
    >
      <template #actions>
        <Button
          label="Add person"
          icon="pi pi-plus"
          @click="openCreate(currentSection?.id ?? null)"
        />
      </template>
    </PageHeader>
    <SocialTabs />

    <section class="people-stats" aria-label="Summary">
      <StatTile
        label="People"
        :value="store.facets.total"
        icon="pi pi-address-book"
        :loading="isFirstLoad"
      />
      <StatTile
        label="Sections"
        :value="store.categories.length"
        icon="pi pi-folder"
        tone="info"
        :loading="isFirstLoad"
      />
      <StatTile
        label="Uncategorized"
        :value="store.facets.uncategorized"
        icon="pi pi-inbox"
        tone="warn"
        :loading="isFirstLoad"
      />
    </section>

    <StateBlock
      v-if="store.error && !store.people.length"
      state="error"
      title="Could not load your people"
      message="Check your connection and try again."
      action-label="Try again"
      action-icon="pi pi-refresh"
      @action="store.loadAll()"
    />
    <StateBlock v-else-if="isFirstLoad" state="loading" title="Loading your people…" />

    <div v-else class="people-layout">
      <aside class="people-rail" aria-label="Sections">
        <div class="people-rail__head">
          <h2>Sections</h2>
          <Button
            icon="pi pi-plus"
            text
            rounded
            size="small"
            aria-label="New section"
            @click="openSection()"
          />
        </div>
        <ul>
          <li>
            <button
              type="button"
              :class="{ on: railActive === 'all' }"
              :aria-pressed="railActive === 'all'"
              @click="pick('all')"
            >
              <span>All people</span><b>{{ store.facets.total }}</b>
            </button>
          </li>
          <li v-for="c in store.categories" :key="c.id" class="people-rail__row">
            <button
              type="button"
              :class="{ on: railActive === String(c.id) }"
              :aria-pressed="railActive === String(c.id)"
              @click="pick(String(c.id))"
            >
              <span>{{ c.name }}</span
              ><b>{{ c.people_count }}</b>
            </button>
            <Button
              icon="pi pi-pencil"
              text
              rounded
              size="small"
              :aria-label="`Rename ${c.name}`"
              @click="openSection(c)"
            />
            <Button
              icon="pi pi-inbox"
              text
              rounded
              size="small"
              severity="secondary"
              :aria-label="`Archive ${c.name}`"
              @click="archiveSection(c)"
            />
          </li>
          <li>
            <button
              type="button"
              :class="{ on: railActive === 'none' }"
              :aria-pressed="railActive === 'none'"
              @click="pick('none')"
            >
              <span>Uncategorized</span><b>{{ store.facets.uncategorized }}</b>
            </button>
          </li>
          <li>
            <button
              type="button"
              :class="{ on: railActive === 'archived' }"
              :aria-pressed="railActive === 'archived'"
              @click="pick('archived')"
            >
              <span>Archived</span><b>{{ store.facets.archived }}</b>
            </button>
          </li>
        </ul>
        <p v-if="!store.categories.length" class="muted">
          No sections yet. Create one to group your people.
        </p>
      </aside>

      <main class="people-main">
        <div class="people-filters" role="search">
          <div class="field grow">
            <label for="people-search">Search</label>
            <InputText
              id="people-search"
              v-model="searchText"
              type="search"
              placeholder="Name, industry, notes, link or tag"
              class="w-full"
            />
          </div>
          <div v-if="platformOptions.length" class="field">
            <label for="f-platform">Platform</label>
            <Select
              input-id="f-platform"
              :model-value="store.filters.platform"
              :options="platformOptions"
              option-label="label"
              option-value="value"
              show-clear
              placeholder="Any"
              @update:model-value="setSelect('platform', $event)"
            />
          </div>
          <div v-if="industryOptions.length" class="field">
            <label for="f-industry">Industry</label>
            <Select
              input-id="f-industry"
              :model-value="store.filters.industry"
              :options="industryOptions"
              show-clear
              placeholder="Any"
              @update:model-value="setSelect('industry', $event)"
            />
          </div>
          <div v-if="tagOptions.length" class="field">
            <label for="f-tag">Tag</label>
            <Select
              input-id="f-tag"
              :model-value="store.filters.tag"
              :options="tagOptions"
              show-clear
              placeholder="Any"
              @update:model-value="setSelect('tag', $event)"
            />
          </div>
        </div>

        <div class="people-results" aria-live="polite">
          <span data-testid="results-count">{{ resultsLabel }}</span>
          <Tag
            v-if="store.activeFilterCount"
            severity="info"
            :value="`${store.activeFilterCount} active filter${store.activeFilterCount === 1 ? '' : 's'}`"
          />
          <Button
            v-if="store.hasAnyFilter"
            label="Clear filters"
            icon="pi pi-filter-slash"
            text
            size="small"
            @click="clearFilters"
          />
        </div>

        <StateBlock
          v-if="store.error"
          state="error"
          title="Could not refresh the list"
          message="Your last results are hidden. Try again."
          action-label="Try again"
          @action="store.fetchPeople()"
        />
        <template v-else-if="!store.people.length && !store.loading">
          <StateBlock
            v-if="showingArchived"
            title="Nothing archived"
            message="People you archive appear here, and you can restore them."
          />
          <StateBlock
            v-else-if="store.activeFilterCount"
            title="No matches"
            message="No saved person matches these filters."
            action-label="Clear filters"
            @action="clearFilters"
          />
          <StateBlock
            v-else-if="currentSection"
            title="No one in this section yet"
            :message="`Add someone to “${currentSection.name}” to see them here.`"
            action-label="Add person to this section"
            action-icon="pi pi-plus"
            @action="openCreate(currentSection.id)"
          />
          <StateBlock
            v-else-if="store.filters.category === 'none'"
            title="Everyone is organised"
            message="Every saved person is in a section."
          />
          <StateBlock
            v-else
            title="No people yet"
            message="Add the first person you want to keep track of."
            action-label="Add person"
            action-icon="pi pi-plus"
            @action="openCreate()"
          />
        </template>

        <DataTable
          v-else
          :value="store.people"
          :loading="store.loading"
          data-key="id"
          :paginator="store.people.length > 10"
          :rows="10"
          striped-rows
        >
          <Column header="Name">
            <template #body="{ data }"
              ><button type="button" class="link" @click="detail = data">
                {{ data.name }}
              </button></template
            >
          </Column>
          <Column header="Platform"
            ><template #body="{ data }">{{
              data.platform ? data.platform_display : '—'
            }}</template></Column
          >
          <Column field="industry" header="Industry"
            ><template #body="{ data }">{{ data.industry || '—' }}</template></Column
          >
          <Column header="Section"
            ><template #body="{ data }">{{
              data.category_name || 'Uncategorized'
            }}</template></Column
          >
          <Column header="Tags">
            <template #body="{ data }">
              <span v-if="!data.tags.length">—</span>
              <span v-else class="tags"
                ><Tag
                  v-for="t in data.tags.slice(0, 3)"
                  :key="t"
                  :value="t"
                  severity="secondary"
                /><small v-if="data.tags.length > 3">+{{ data.tags.length - 3 }}</small></span
              >
            </template>
          </Column>
          <Column header="Actions">
            <template #body="{ data }">
              <Button
                v-if="!data.is_archived"
                icon="pi pi-pencil"
                text
                rounded
                size="small"
                :aria-label="`Edit ${data.name}`"
                @click="openEdit(data)"
              />
              <Button
                v-if="!data.is_archived"
                icon="pi pi-inbox"
                text
                rounded
                size="small"
                severity="secondary"
                :aria-label="`Archive ${data.name}`"
                @click="archive(data)"
              />
              <Button
                v-else
                icon="pi pi-replay"
                text
                rounded
                size="small"
                :aria-label="`Restore ${data.name}`"
                @click="restore(data)"
              />
            </template>
          </Column>
        </DataTable>
      </main>
    </div>

    <Drawer
      v-model:visible="drawerOpen"
      position="right"
      :header="detail?.name"
      class="people-drawer"
    >
      <dl v-if="detail" class="detail">
        <dt>Platform</dt>
        <dd>{{ detail.platform ? detail.platform_display : 'Not set' }}</dd>
        <dt>Profile link</dt>
        <dd>
          <a
            v-if="safeUrl(detail.profile_url)"
            :href="safeUrl(detail.profile_url)"
            target="_blank"
            rel="noopener noreferrer"
            >{{ detail.profile_url }}</a
          ><template v-else>Not set</template>
        </dd>
        <dt>Industry</dt>
        <dd>{{ detail.industry || 'Not set' }}</dd>
        <dt>Section</dt>
        <dd>{{ detail.category_name || 'Uncategorized' }}</dd>
        <dt>Tags</dt>
        <dd>
          <span v-if="!detail.tags.length">None</span
          ><span v-else class="tags"
            ><Tag v-for="t in detail.tags" :key="t" :value="t" severity="secondary"
          /></span>
        </dd>
        <dt>Notes</dt>
        <dd class="notes">{{ detail.notes || 'None' }}</dd>
      </dl>
      <div v-if="detail" class="detail__actions">
        <template v-if="!detail.is_archived">
          <Button label="Edit" icon="pi pi-pencil" @click="openEdit(detail)" />
          <Button
            label="Archive"
            icon="pi pi-inbox"
            severity="secondary"
            outlined
            @click="archive(detail)"
          />
        </template>
        <template v-else>
          <Button label="Restore" icon="pi pi-replay" @click="restore(detail)" />
          <Button
            label="Delete permanently"
            icon="pi pi-trash"
            severity="danger"
            outlined
            @click="removeForever(detail)"
          />
        </template>
      </div>
    </Drawer>

    <Dialog
      v-model:visible="editor.open"
      modal
      :header="editor.id ? 'Edit person' : 'Add person'"
      :style="{ width: '34rem', maxWidth: '95vw' }"
    >
      <form class="form" novalidate @submit.prevent="submitPerson">
        <p v-if="editor.message" class="error" role="alert">{{ editor.message }}</p>
        <div class="field">
          <label for="p-name">Name <span class="req">Required</span></label>
          <InputText
            id="p-name"
            v-model="editor.form.name"
            maxlength="150"
            :invalid="!!editor.errors.name"
            aria-required="true"
            autofocus
          />
          <small v-if="editor.errors.name" class="error">{{ editor.errors.name }}</small>
        </div>
        <div class="row">
          <div class="field">
            <label for="p-platform">Platform <span class="opt">Optional</span></label>
            <Select
              input-id="p-platform"
              v-model="editor.form.platform"
              :options="platformChoices"
              option-label="label"
              option-value="value"
              show-clear
              placeholder="Not set"
            />
            <small v-if="editor.errors.platform" class="error">{{ editor.errors.platform }}</small>
          </div>
          <div class="field">
            <label for="p-section">Section <span class="opt">Optional</span></label>
            <Select
              input-id="p-section"
              v-model="editor.form.category"
              :options="sectionOptions"
              option-label="label"
              option-value="value"
              show-clear
              placeholder="Uncategorized"
            />
            <small v-if="editor.errors.category" class="error">{{ editor.errors.category }}</small>
          </div>
        </div>
        <div class="field">
          <label for="p-url">Profile link <span class="opt">Optional</span></label>
          <InputText
            id="p-url"
            v-model="editor.form.profile_url"
            type="url"
            placeholder="https://…"
            :invalid="!!editor.errors.profile_url"
          />
          <small v-if="editor.errors.profile_url" class="error">{{
            editor.errors.profile_url
          }}</small>
        </div>
        <div class="field">
          <label for="p-industry">Industry or field <span class="opt">Optional</span></label>
          <InputText id="p-industry" v-model="editor.form.industry" maxlength="120" />
          <small v-if="editor.errors.industry" class="error">{{ editor.errors.industry }}</small>
        </div>
        <div class="field">
          <label for="p-tags">Tags <span class="opt">Optional</span></label>
          <InputText
            id="p-tags"
            v-model="editor.tagsText"
            placeholder="Separate tags with commas"
            :invalid="!!editor.errors.tags"
          />
          <small v-if="editor.errors.tags" class="error">{{ editor.errors.tags }}</small>
        </div>
        <div class="field">
          <label for="p-notes">Notes <span class="opt">Optional</span></label>
          <Textarea
            id="p-notes"
            v-model="editor.form.notes"
            rows="4"
            auto-resize
            maxlength="5000"
          />
          <small v-if="editor.errors.notes" class="error">{{ editor.errors.notes }}</small>
        </div>
        <div class="form__actions">
          <Button
            type="button"
            label="Cancel"
            severity="secondary"
            text
            @click="editor.open = false"
          />
          <Button
            type="submit"
            :label="editor.id ? 'Save changes' : 'Add person'"
            :loading="store.saving"
          />
        </div>
      </form>
    </Dialog>

    <Dialog
      v-model:visible="sectionDialog.open"
      modal
      :header="sectionDialog.id ? 'Rename section' : 'New section'"
      :style="{ width: '26rem', maxWidth: '95vw' }"
    >
      <form class="form" novalidate @submit.prevent="submitSection">
        <p v-if="sectionDialog.message" class="error" role="alert">{{ sectionDialog.message }}</p>
        <div class="field">
          <label for="s-name">Section name <span class="req">Required</span></label>
          <InputText
            id="s-name"
            v-model="sectionDialog.name"
            maxlength="80"
            :invalid="!!sectionDialog.errors.name"
            autofocus
          />
          <small v-if="sectionDialog.errors.name" class="error">{{
            sectionDialog.errors.name
          }}</small>
        </div>
        <div class="form__actions">
          <Button
            type="button"
            label="Cancel"
            severity="secondary"
            text
            @click="sectionDialog.open = false"
          />
          <Button
            type="submit"
            :label="sectionDialog.id ? 'Save name' : 'Create section'"
            :loading="store.saving"
          />
        </div>
      </form>
    </Dialog>
  </div>
</template>

<style scoped>
.people-page {
  max-width: 80rem;
  margin: 0 auto;
  padding: 1rem;
}
.people-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(11rem, 1fr));
  gap: 1rem;
  margin-bottom: 1.25rem;
}
.people-layout {
  display: grid;
  grid-template-columns: 16rem 1fr;
  gap: 1.25rem;
  align-items: start;
}
@media (max-width: 52rem) {
  .people-layout {
    grid-template-columns: 1fr;
  }
}
.people-rail {
  border: 1px solid var(--p-content-border-color, #e2e8f0);
  border-radius: var(--ds-radius, 18px);
  padding: 0.75rem;
  background: var(--ds-surface, #fff);
}
.people-rail__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 0.25rem 0.5rem;
}
.people-rail__head h2 {
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  margin: 0;
  color: var(--p-text-muted-color, #64748b);
}
.people-rail ul {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.15rem;
}
.people-rail__row {
  display: grid;
  grid-template-columns: 1fr auto auto;
  align-items: center;
}
.people-rail button:not(.p-button) {
  all: unset;
  box-sizing: border-box;
  width: 100%;
  display: flex;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.55rem 0.7rem;
  border-radius: var(--ds-radius-sm, 12px);
  cursor: pointer;
}
.people-rail button:not(.p-button):hover {
  background: var(--p-content-hover-background, #f1f5f9);
}
.people-rail button:not(.p-button):focus-visible {
  outline: 2px solid var(--ds-accent-1, #6366f1);
  outline-offset: -2px;
}
.people-rail button.on {
  background: color-mix(in srgb, var(--ds-accent-1, #6366f1) 14%, transparent);
  font-weight: 600;
}
.muted {
  color: var(--p-text-muted-color, #64748b);
  font-size: 0.85rem;
  padding: 0.5rem;
}
.people-filters {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  align-items: flex-end;
  margin-bottom: 0.75rem;
}
.field {
  display: grid;
  gap: 0.3rem;
  min-width: 10rem;
}
.field.grow {
  flex: 1 1 16rem;
}
.field label {
  font-size: 0.8rem;
  font-weight: 600;
}
.req {
  color: var(--ds-danger, #ef4444);
  font-weight: 500;
  font-size: 0.72rem;
  margin-inline-start: 0.35rem;
}
.opt {
  color: var(--p-text-muted-color, #64748b);
  font-weight: 400;
  font-size: 0.72rem;
  margin-inline-start: 0.35rem;
}
.error {
  color: var(--ds-danger, #ef4444);
}
.people-results {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin: 0.25rem 0 0.75rem;
  font-size: 0.9rem;
}
.link {
  all: unset;
  cursor: pointer;
  font-weight: 600;
  color: var(--ds-accent-1, #6366f1);
}
.link:hover {
  text-decoration: underline;
}
.link:focus-visible {
  outline: 2px solid var(--ds-accent-1, #6366f1);
  outline-offset: 2px;
}
.tags {
  display: inline-flex;
  flex-wrap: wrap;
  gap: 0.3rem;
  align-items: center;
}
.detail {
  display: grid;
  grid-template-columns: 8rem 1fr;
  gap: 0.6rem 1rem;
  margin: 0;
}
.detail dt {
  font-weight: 600;
  color: var(--p-text-muted-color, #64748b);
}
.detail dd {
  margin: 0;
  overflow-wrap: anywhere;
}
.detail .notes {
  white-space: pre-wrap;
}
.detail__actions {
  display: flex;
  gap: 0.5rem;
  margin-top: 1.5rem;
  flex-wrap: wrap;
}
.form {
  display: grid;
  gap: 1rem;
}
.form .row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.75rem;
}
@media (max-width: 36rem) {
  .form .row {
    grid-template-columns: 1fr;
  }
}
.form__actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
}
</style>
