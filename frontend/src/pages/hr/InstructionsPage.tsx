import PageHeader from '@/components/common/PageHeader'

const topics = [
  { title: 'How to Apply Leave', detail: 'Step-by-step guidance for leave request submission and approvals.' },
  { title: 'Managing Assets', detail: 'Create and assign employee assets with ease.' },
  { title: 'Submitting Expenses', detail: 'Track and claim work-related expenses.' },
  { title: 'Time Sheet Process', detail: 'Review timesheet submission and due date workflow.' },
  { title: 'Employee Help', detail: 'Access HR policies, tutorials, and quick reference links.' },
]

export default function InstructionsPage() {
  return (
    <div className="flex flex-col h-full">
      <PageHeader title="HR Help & Instructions" subtitle="Guided workflows inspired by CEIPAL reference screens" />
      <div className="flex-1 p-6 space-y-6">
        <div className="grid gap-4 md:grid-cols-2">
          {topics.map((topic) => (
            <div key={topic.title} className="card p-6 hover:shadow-lg transition-shadow">
              <h3 className="text-lg font-semibold text-[#1C1C1E]">{topic.title}</h3>
              <p className="text-sm text-ios-gray mt-2">{topic.detail}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
