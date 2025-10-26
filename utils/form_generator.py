from docx import Document
from docx.shared import Pt, Inches

def isValid(bool_value: bool) -> str:
    """Check if the provided value is a valid boolean."""
    return "X" if bool_value else " "


def get_record_structure()->str:
    """Returns the structure of the medical record as a string."""
    return """
    {
        "diagnosis_codes": list[str],
        "diagnosis_descriptions": list[str],
        "procedure_codes": list[str],
        "procedure_descriptions": list[str],
        "ina_cbg_codes": str,
        "level_severity": str,
    }
    """


def generate_form_verifikasi_inacbg(record: dict, output_path: str) -> str:
    """Generates a Word document for the Form Verifikasi INA-CBGs."""
    
    # Create a new Document
    doc = Document()
    doc.core_properties.title = "Form Verifikasi INA-CBGs (Dummy Template)"
    doc.styles['Normal'].font.name = 'Calibri'
    doc.styles['Normal'].font.size = Pt(11)

    # Header
    doc.add_heading('FORM VERIFIKASI (INA-CBG\'s)', level=1)

    doc.add_paragraph(f'Rumah Sakit: {record.get("hospital_name", "___________")}    Kode RS: {record.get("hospital_code", "___________")}')
    doc.add_paragraph(f'Alamat: {record.get("hospital_address", "__________________________________________")}')
    doc.add_paragraph('---------------------------------------------------------------------------------')

    # Patient Identity
    doc.add_heading('Identitas Pasien', level=2)
    p = doc.add_paragraph()
    p.add_run('No. Rekam Medis: ').bold = True
    p.add_run(f"{record.get('medical_record_number', '____________________')}    ")
    p.add_run('Nama Pasien: ').bold = True
    p.add_run(f"{record.get('patient_name', '__________________________')}")

    p = doc.add_paragraph()
    p.add_run('No. Kartu BPJS: ').bold = True
    p.add_run(f"{record.get('bpjs_card_number', '__________________________')}    ")
    p.add_run('No. SEP: ').bold = True
    p.add_run(f"{record.get('sep_number', '__________________________')}")

    p = doc.add_paragraph()
    p.add_run('Tanggal Lahir (Tgl/Bln/Thn): ').bold = True
    p.add_run(f"{record.get('birth_date', '____/____/______')}    ")
    p.add_run('Jenis Kelamin: ').bold = True
    p.add_run(f'({isValid(record.get("gender", "") == "Laki-laki")}) Laki-laki   ({isValid(record.get("gender", "") == "Perempuan")}) Perempuan')

    # Care Data
    doc.add_heading('Data Perawatan', level=2)
    p = doc.add_paragraph()
    p.add_run('Tanggal Masuk: ').bold = True
    p.add_run(f"{record.get('admission_date', '____/____/______')}    ")
    p.add_run('Tanggal Keluar: ').bold = True
    p.add_run(f"{record.get('discharge_date', '____/____/______')}    ")
    p.add_run('Lama Rawat: ').bold = True
    p.add_run(f"{record.get('length_of_stay', '______')} hari")

    p = doc.add_paragraph()
    p.add_run('Jenis Perawatan: ').bold = True
    p.add_run(f'({isValid(record.get("treatment_type", "") == "Rawat Inap")}) Rawat Inap   ({isValid(record.get("treatment_type", "") == "Rawat Jalan")}) Rawat Jalan    ')
    p.add_run('Kelas Perawatan: ').bold = True
    p.add_run(f'({isValid(record.get("treatment_class", "") == "Kls 1")}) Kls 1   ({isValid(record.get("treatment_class", "") == "Kls 2")}) Kls 2   ({isValid(record.get("treatment_class", "") == "Kls 3")}) Kls 3   ({isValid(record.get("treatment_class", "") == "VIP")}) VIP')

    p = doc.add_paragraph()
    p.add_run('Cara Pulang: ').bold = True
    p.add_run(f'({isValid(record.get("discharge_method", "") == "Sembuh")}) Sembuh   ({isValid(record.get("discharge_method", "") == "Dirujuk")}) Dirujuk   ({isValid(record.get("discharge_method", "") == "Pulang Paksa")}) Pulang Paksa   ({isValid(record.get("discharge_method", "") == "Meninggal")}) Meninggal')

    # Diagnosis table
    doc.add_heading('Diagnosa (Berdasarkan ICD-10)', level=2)
    table = doc.add_table(rows=1, cols=3)
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'No'
    hdr_cells[1].text = 'Kode (ICD-10)'
    hdr_cells[2].text = 'Diagnosa'
    for i in range(len(record.get('diagnosis_codes', []))):
        row_cells = table.add_row().cells
        row_cells[0].text = str(i+1)
        row_cells[1].text = f"{record.get('diagnosis_codes', '________________')[i]}"
        row_cells[2].text = f'{record.get("diagnosis_descriptions","________________________________________________")[i]}'


    # Procedures table
    doc.add_heading('Prosedur / Tindakan (Berdasarkan ICD-CM)', level=2)
    table2 = doc.add_table(rows=1, cols=3)
    hdr_cells = table2.rows[0].cells
    hdr_cells[0].text = 'No'
    hdr_cells[1].text = 'Kode (ICD-CM)'
    hdr_cells[2].text = 'Prosedur/Tindakan'
    for i in range(len(record.get('procedure_codes', []))):
        row_cells = table2.add_row().cells
        row_cells[0].text = str(i+1)
        row_cells[1].text = f"{record.get('procedure_codes', '__________')[i]}"
        row_cells[2].text = f"{record.get('procedure_descriptions', '________________________________________________')[i]}"


    # CMG Special
    doc.add_heading('Spesial CMG', level=2)
    doc.add_paragraph(f'1. Prosedur: {record.get("cmg_procedure", "__________________________")}')
    doc.add_paragraph(f'2. Drugs: {record.get("cmg_drugs", "__________________________")}')
    doc.add_paragraph(f'3. Investigasi: {record.get("cmg_investigasi", "__________________________")}')
    doc.add_paragraph(f'4. Protesis: {record.get("cmg_protesis", "__________________________")}')

    # INA CBG & Costs
    doc.add_heading('INA-CBGs & Biaya', level=2)
    p = doc.add_paragraph()
    p.add_run('Kode INA-CBGs: ').bold = True
    p.add_run(f"{record.get('ina_cbg_codes', '__________________________')}")
    p.add_run('Level Severity: ').bold = True
    p.add_run(f"{record.get('level_severity', '__________')}")

    p = doc.add_paragraph()
    p.add_run('Total Biaya (Rp): ').bold = True
    p.add_run(f"{record.get('total_cost', '____________________')}    ")
    p.add_run('Total Dijamin (Rp): ').bold = True
    p.add_run(f"{record.get('total_covered', '____________________')}")

    # Signatures
    doc.add_paragraph('\n\nJakarta, ______________ 20____\n')
    doc.add_paragraph(f'Coder: {record.get("coder", "______________________")}        NIP: {record.get("coder_nip", "__________________")}')
    doc.add_paragraph(f'Dokter Penanggung Jawab: {record.get("responsible_doctor", "______________________")}')
    doc.add_paragraph(f'Persetujuan Komite Medik*: {record.get("medical_committee_approval", "______________________")}')

    # Save file
    doc.save(output_path)