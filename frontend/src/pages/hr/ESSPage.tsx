import PageHeader from '@/components/common/PageHeader'

const cards = [
  { title: 'Leave Requests', description: 'Submit and track leave requests from one place.' },
  { title: 'Expense Claims', description: 'Submit expense claims and view approval status.' },
  { title: 'Timesheet Activity', description: 'Review your time sheet history and pending approvals.' },
  { title: 'Notifications', description: 'Keep track of important HR alerts and approvals.' },
]

export default function ESSPage() {
  return (
    <div className="flex flex-col h-full">
      <PageHeader title="Employee Self-Service" subtitle="CEIPAL-style employee self-service experience" />
      <div className="flex-1 p-6 space-y-6">
        <div className="grid gap-4 md:grid-cols-2">
          {cards.map((card) => (
            <div key={card.title} className="card p-6 hover:shadow-lg transition-shadow">
              <h3 className="text-lg font-semibold text-[#1C1C1E]">{card.title}</h3>
              <p className="text-sm text-ios-gray mt-2">{card.description}</p>
            </div>
          ))}
        </div>
        <div className="card p-6">
          <h3 className="text-lg font-semibold text-[#1C1C1E]">Quick Actions</h3>
          <div className="grid gap-3 mt-4 md:grid-cols-3">
            {['Apply Leave', 'Claim Expense', 'Submit Timesheet', 'View Payslip', 'Update Profile'].map(action => (
              <button key={action} className="rounded-2xl border border-ios-gray5 px-4 py-3 text-left text-sm font-medium text-[#1C1C1E] hover:bg-ios-gray6 transition">
                {action}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
