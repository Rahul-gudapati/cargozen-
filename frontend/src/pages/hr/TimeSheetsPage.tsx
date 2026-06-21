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
import type { TimeSheet, Employee } from '@/types'

const columns = [
  { key: 'timesheet_no', label: 'Timesheet #', sortable: true, width: '120px' },
  { key: 'employee_name', label: 'Employee' },
  { key: 'week_start', label: 'Week Start' },
  { key: 'submitted_date', label: 'Submitted' },
  { key: 'status', label: 'Status', render: (v: unknown) => <StatusBadge status={v as string} /> },
]

const defaultForm = {
  timesheet_no: '',
  employee_id: '',
  week_start: '',
  submitted_date: '',
  status: 'DRAFT',
  notes: '',
}

type TimeSheetForm = typeof defaultForm

export default function TimeSheetsPage() {
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [isModalOpen, setModalOpen] = useState(false)
  const [editingTimeSheet, setEditingTimeSheet] = useState<TimeSheet | null>(null)
  const queryClient = useQueryClient()
  const { register, handleSubmit, reset } = useForm<TimeSheetForm>({ defaultValues: defaultForm })

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['hr-time-sheets', page, search],
    queryFn: async () => {
      const res = await apiClient.get('/api/hr/time-sheets', { params: { page, limit: 20, search: search || undefined } })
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
    mutationFn: async (payload: TimeSheetForm) => {
      const body = { ...payload, employee_id: Number(payload.employee_id) }
      return editingTimeSheet
        ? apiClient.put(`/api/hr/time-sheets/${editingTimeSheet.timesheet_id}`, body)
        : apiClient.post('/api/hr/time-sheets', body)
    },
    onSuccess: () => {
      toast.success(editingTimeSheet ? 'Time sheet updated!' : 'Time sheet created!')
      queryClient.invalidateQueries({ queryKey: ['hr-time-sheets'] })
      setModalOpen(false)
      reset(defaultForm)
      setEditingTimeSheet(null)
    },
    onError: (err: unknown) => {
      const e = err as { response?: { data?: { detail?: string } } }
      toast.error(e.response?.data?.detail || 'Operation failed')
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => apiClient.delete(`/api/hr/time-sheets/${id}`),
    onSuccess: () => {
      toast.success('Time sheet cancelled')
      queryClient.invalidateQueries({ queryKey: ['hr-time-sheets'] })
    },
  })

  const openNew = () => { reset(defaultForm); setEditingTimeSheet(null); setModalOpen(true) }
  const openEdit = (record: TimeSheet) => {
    setEditingTimeSheet(record)
    reset({
      timesheet_no: record.timesheet_no,
      employee_id: record.employee_id ? String(record.employee_id) : '',
      week_start: record.week_start,
      submitted_date: record.submitted_date || '',
      status: record.status || 'DRAFT',
      notes: record.notes || '',
    })
    setModalOpen(true)
  }

  return (
    <div className="flex flex-col h-full">
      <PageHeader title="Time Sheets" subtitle="Track employee time sheet entries" onNew={openNew} newLabel="New Time Sheet" />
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
          getRowKey={(row) => (row as TimeSheet).timesheet_id}
          rowActions={(row) => {
            const record = row as TimeSheet
            return (
              <>
                <button onClick={() => openEdit(record)} className="text-blue-500 hover:text-blue-700 p-1">
                  <Edit2 size={15} />
                </button>
                <button onClick={() => { if (confirm('Cancel this time sheet?')) deleteMutation.mutate(record.timesheet_id) }} className="text-red-400 hover:text-red-600 p-1">
                  <Trash2 size={15} />
                </button>
              </>
            )
          }}
        />
      </div>

      <Modal
        isOpen={isModalOpen}
        onClose={() => { setModalOpen(false); setEditingTimeSheet(null) }}
        title={editingTimeSheet ? 'Edit Time Sheet' : 'New Time Sheet'}
        size="lg"
        footer={
          <>
            <button className="btn-secondary" onClick={() => { setModalOpen(false); setEditingTimeSheet(null) }}>Cancel</button>
            <button className="btn-primary" onClick={handleSubmit((data) => saveMutation.mutate(data))}>
              {saveMutation.isLoading ? 'Saving...' : 'Save'}
            </button>
          </>
        }
      >
        <form className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Timesheet #</label>
            <input className="input" {...register('timesheet_no')} placeholder="TS-001" />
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
            <label className="label">Week Start</label>
            <input className="input" type="date" {...register('week_start')} />
          </div>
          <div>
            <label className="label">Submitted Date</label>
            <input className="input" type="date" {...register('submitted_date')} />
          </div>
          <div>
            <label className="label">Status</label>
            <select className="input" {...register('status')}>
              <option value="DRAFT">DRAFT</option>
              <option value="SUBMITTED">SUBMITTED</option>
              <option value="APPROVED">APPROVED</option>
            </select>
          </div>
          <div className="col-span-2">
            <label className="label">Notes</label>
            <textarea className="input h-24" {...register('notes')} />
          </div>
        </form>
      </Modal>
    </div>
  )
}
