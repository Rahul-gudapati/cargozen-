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
import type { Absence, Employee } from '@/types'

const columns = [
  { key: 'employee_name', label: 'Employee', sortable: true },
  { key: 'leave_type', label: 'Leave Type' },
  { key: 'start_date', label: 'From' },
  { key: 'end_date', label: 'To' },
  { key: 'status', label: 'Status', render: (v: unknown) => <StatusBadge status={v as string} /> },
  { key: 'reason', label: 'Reason' },
]

const defaultForm = {
  employee_id: '',
  leave_type: '',
  start_date: '',
  end_date: '',
  status: 'PENDING',
  reason: '',
}

type AbsenceForm = typeof defaultForm

export default function AbsenceManagementPage() {
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [isModalOpen, setModalOpen] = useState(false)
  const [editingRecord, setEditingRecord] = useState<Absence | null>(null)
  const queryClient = useQueryClient()
  const { register, handleSubmit, reset } = useForm<AbsenceForm>({ defaultValues: defaultForm })

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['hr-absences', page, search],
    queryFn: async () => {
      const res = await apiClient.get('/api/hr/absence-management', { params: { page, limit: 20, search: search || undefined } })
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
    mutationFn: async (payload: AbsenceForm) => {
      const body = { ...payload, employee_id: Number(payload.employee_id) }
      return editingRecord
        ? apiClient.put(`/api/hr/absence-management/${editingRecord.absence_id}`, body)
        : apiClient.post('/api/hr/absence-management', body)
    },
    onSuccess: () => {
      toast.success(editingRecord ? 'Absence updated!' : 'Absence created!')
      queryClient.invalidateQueries({ queryKey: ['hr-absences'] })
      setModalOpen(false)
      reset(defaultForm)
      setEditingRecord(null)
    },
    onError: (err: unknown) => {
      const e = err as { response?: { data?: { detail?: string } } }
      toast.error(e.response?.data?.detail || 'Operation failed')
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => apiClient.delete(`/api/hr/absence-management/${id}`),
    onSuccess: () => {
      toast.success('Absence request cancelled')
      queryClient.invalidateQueries({ queryKey: ['hr-absences'] })
    },
  })

  const openNew = () => { reset(defaultForm); setEditingRecord(null); setModalOpen(true) }
  const openEdit = (record: Absence) => {
    setEditingRecord(record)
    reset({
      employee_id: record.employee_id ? String(record.employee_id) : '',
      leave_type: record.leave_type,
      start_date: record.start_date,
      end_date: record.end_date,
      status: record.status || 'PENDING',
      reason: record.reason || '',
    })
    setModalOpen(true)
  }

  return (
    <div className="flex flex-col h-full">
      <PageHeader title="Absence Management" subtitle="Track employee leave requests" onNew={openNew} newLabel="New Leave" />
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
          getRowKey={(row) => (row as Absence).absence_id}
          rowActions={(row) => {
            const record = row as Absence
            return (
              <>
                <button onClick={() => openEdit(record)} className="text-blue-500 hover:text-blue-700 p-1">
                  <Edit2 size={15} />
                </button>
                <button onClick={() => { if (confirm('Cancel this leave request?')) deleteMutation.mutate(record.absence_id) }} className="text-red-400 hover:text-red-600 p-1">
                  <Trash2 size={15} />
                </button>
              </>
            )
          }}
        />
      </div>

      <Modal
        isOpen={isModalOpen}
        onClose={() => { setModalOpen(false); setEditingRecord(null) }}
        title={editingRecord ? 'Edit Leave Request' : 'New Leave Request'}
        size="lg"
        footer={
          <>
            <button className="btn-secondary" onClick={() => { setModalOpen(false); setEditingRecord(null) }}>Cancel</button>
            <button className="btn-primary" onClick={handleSubmit((data) => saveMutation.mutate(data))}>
              {saveMutation.isLoading ? 'Saving...' : 'Save'}
            </button>
          </>
        }
      >
        <form className="grid grid-cols-2 gap-4">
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
            <label className="label">Leave Type</label>
            <input className="input" {...register('leave_type')} placeholder="Annual Leave" />
          </div>
          <div>
            <label className="label">Start Date</label>
            <input className="input" type="date" {...register('start_date')} />
          </div>
          <div>
            <label className="label">End Date</label>
            <input className="input" type="date" {...register('end_date')} />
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
            <label className="label">Reason</label>
            <textarea className="input h-24" {...register('reason')} />
          </div>
        </form>
      </Modal>
    </div>
  )
}
