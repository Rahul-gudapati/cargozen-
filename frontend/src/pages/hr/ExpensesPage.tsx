import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Edit2, Trash2 } from 'lucide-react'
import toast from 'react-hot-toast'
import apiClient from '@/api/client'
import DataTable from '@/components/common/DataTable/DataTable'
import PageHeader from '@/components/common/PageHeader'
import Modal from '@/components/common/Modal'
import StatusBadge from '@/components/common/StatusBadge'
import { useForm } from 'react-hook-form'
import type { Expense, Employee } from '@/types'

const columns = [
  { key: 'expense_no', label: 'Expense #', sortable: true, width: '110px' },
  { key: 'employee_name', label: 'Employee' },
  { key: 'expense_type', label: 'Type' },
  { key: 'expense_date', label: 'Date' },
  { key: 'amount', label: 'Amount' },
  { key: 'currency', label: 'Currency' },
  { key: 'status', label: 'Status', render: (v: unknown) => <StatusBadge status={v as string} /> },
]

const defaultForm = {
  expense_no: '',
  employee_id: '',
  expense_type: '',
  expense_date: '',
  amount: 0,
  currency: 'USD',
  status: 'PENDING',
  description: '',
}

type ExpenseForm = typeof defaultForm

export default function ExpensesPage() {
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [isModalOpen, setModalOpen] = useState(false)
  const [editingExpense, setEditingExpense] = useState<Expense | null>(null)
  const queryClient = useQueryClient()
  const { register, handleSubmit, reset } = useForm<ExpenseForm>({ defaultValues: defaultForm })

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['hr-expenses', page, search],
    queryFn: async () => {
      const res = await apiClient.get('/api/hr/expenses', { params: { page, limit: 20, search: search || undefined } })
      return res.data
    },
  })

  const { data: employees } = useQuery({
    queryKey: ['hr-employees-select'],
    queryFn: async () => {
      const res = await apiClient.get('/api/hr/employees', { params: { page: 1, limit: 200 } })
      return res.data.data
    },
    staleTime: 1000 * 60 * 5,
  })

  const saveMutation = useMutation({
    mutationFn: async (payload: ExpenseForm) => {
      const body = {
        ...payload,
        employee_id: Number(payload.employee_id),
      }
      return editingExpense
        ? apiClient.put(`/api/hr/expenses/${editingExpense.expense_id}`, body)
        : apiClient.post('/api/hr/expenses', body)
    },
    onSuccess: () => {
      toast.success(editingExpense ? 'Expense updated!' : 'Expense created!')
      queryClient.invalidateQueries({ queryKey: ['hr-expenses'] })
      setModalOpen(false)
      reset(defaultForm)
      setEditingExpense(null)
    },
    onError: (err: unknown) => {
      const e = err as { response?: { data?: { detail?: string } } }
      toast.error(e.response?.data?.detail || 'Operation failed')
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => apiClient.delete(`/api/hr/expenses/${id}`),
    onSuccess: () => {
      toast.success('Expense cancelled')
      queryClient.invalidateQueries({ queryKey: ['hr-expenses'] })
    },
  })

  const openNew = () => { reset(defaultForm); setEditingExpense(null); setModalOpen(true) }
  const openEdit = (record: Expense) => {
    setEditingExpense(record)
    reset({
      expense_no: record.expense_no,
      employee_id: record.employee_id ? String(record.employee_id) : '',
      expense_type: record.expense_type,
      expense_date: record.expense_date,
      amount: record.amount,
      currency: record.currency || 'USD',
      status: record.status || 'PENDING',
      description: record.description || '',
    })
    setModalOpen(true)
  }

  return (
    <div className="flex flex-col h-full">
      <PageHeader title="Expenses" subtitle="Manage employee expense claims" onNew={openNew} newLabel="New Expense" />
      <div className="flex-1 p-6 overflow-hidden">
        <DataTable
          columns={columns}
          data={data?.data || []}
          total={data?.total || 0}
          page={page}
          limit={20}
          onPageChange={setPage}
          onSearch={setSearch}
          onRefresh={() => refetch()}
          isLoading={isLoading}
          getRowKey={(row) => (row as Expense).expense_id}
          rowActions={(row) => {
            const record = row as Expense
            return (
              <>
                <button onClick={() => openEdit(record)} className="text-blue-500 hover:text-blue-700 p-1">
                  <Edit2 size={15} />
                </button>
                <button onClick={() => { if (confirm('Cancel this expense claim?')) deleteMutation.mutate(record.expense_id) }} className="text-red-400 hover:text-red-600 p-1">
                  <Trash2 size={15} />
                </button>
              </>
            )
          }}
        />
      </div>

      <Modal
        isOpen={isModalOpen}
        onClose={() => { setModalOpen(false); setEditingExpense(null) }}
        title={editingExpense ? 'Edit Expense' : 'New Expense'}
        size="lg"
        footer={
          <>
            <button className="btn-secondary" onClick={() => { setModalOpen(false); setEditingExpense(null) }}>Cancel</button>
            <button className="btn-primary" onClick={handleSubmit((data) => saveMutation.mutate(data))}>
              {saveMutation.isLoading ? 'Saving...' : 'Save'}
            </button>
          </>
        }
      >
        <form className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Expense #</label>
            <input className="input" {...register('expense_no')} placeholder="EXP-001" />
          </div>
          <div>
            <label className="label">Employee</label>
            <select className="input" {...register('employee_id')}>
              <option value="">Select employee</option>
              {employees?.map((emp: Employee) => (
                <option key={emp.employee_id} value={emp.employee_id}>{`${emp.first_name} ${emp.last_name}`}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Expense Type</label>
            <input className="input" {...register('expense_type')} placeholder="Travel" />
          </div>
          <div>
            <label className="label">Expense Date</label>
            <input className="input" type="date" {...register('expense_date')} />
          </div>
          <div>
            <label className="label">Amount</label>
            <input className="input" type="number" step="0.01" {...register('amount', { valueAsNumber: true })} />
          </div>
          <div>
            <label className="label">Currency</label>
            <input className="input" {...register('currency')} />
          </div>
          <div>
            <label className="label">Status</label>
            <select className="input" {...register('status')}>
              <option value="PENDING">PENDING</option>
              <option value="APPROVED">APPROVED</option>
              <option value="REJECTED">REJECTED</option>
            </select>
          </div>
          <div className="col-span-2">
            <label className="label">Description</label>
            <textarea className="input h-24" {...register('description')} />
          </div>
        </form>
      </Modal>
    </div>
  )
}
