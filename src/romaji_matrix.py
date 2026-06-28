import openpyxl
import sys

class RomajiMatrix:
    
    def __init__(self,
                 row_strokes: list[str],
                 row_meanings: list[str],
                 col_strokes: list[str],
                 col_meanings: list[str],
                 matrix: list[list[str]]):
        self.row_strokes = row_strokes
        self.row_meanings = row_meanings
        self.col_strokes = col_strokes
        self.col_meanings = col_meanings
        self.matrix = matrix

    def __str__(self) -> str:
        lines = []
        lines.append(str(self.col_strokes))
        lines.append(str(self.row_strokes))
        for idx in range(len(self.row_strokes)):
            lines.append(f"{self.row_strokes[idx]}: {self.matrix[idx]}")
        return '\n'.join(lines)

    def to_roman_kana_dict(self) -> dict[str, str]:
        roman_kana_dict = {}
        for r_idx, row_stroke in enumerate(self.row_strokes):
            for c_idx, col_stroke in enumerate(self.col_strokes):
                roman = (
                    ('' if row_stroke == 'NULL' else row_stroke) +
                    ('' if col_stroke == 'NULL' else col_stroke))
                kana = self.matrix[r_idx][c_idx]
                if roman and kana:
                    roman_kana_dict[roman] = kana
        return roman_kana_dict

    def to_googleime(self) -> str:
        roman_kana_dict = self.to_roman_kana_dict()
        lines = []
        for roman, kana in roman_kana_dict.items():
            # Google日本語入力の場合、「う゛」ではなく「ゔ」を使う
            kana = kana.replace('う゛', 'ゔ')   
            lines.append(f"{roman}\t{kana}")
        return '\n'.join(lines)

def read_from_excel(filepath: str, sheet_name: str = 'Sheet1') -> RomajiMatrix:

    wb = openpyxl.load_workbook(filepath, data_only=True)
    
    # シートの存在確認
    if sheet_name not in wb.sheetnames:
        raise ValueError(f"シート '{sheet_name}' が見つかりません。利用可能なシート: {', '.join(wb.sheetnames)}")
    ws = wb[sheet_name]

    col_strokes = []
    col_meanings = []
    row_strokes = []
    row_meanings = []
    matrix = []

    for row in ws.iter_rows(values_only=True):

        row = [None if cell and str(cell).startswith('#') else cell for cell in row]

        # 行の全要素がNoneまたは空文字列の場合はスキップ
        if all(cell is None or str(cell).strip() == '' for cell in row):
            continue

        if str(row[0]) == 'HEADER':
            col_strokes = row[2:]
        
        elif str(row[0]) == 'MEANING':
            col_meanings = row[2:]

        else:
            row_stroke = row[0]
            row_meaning = row[1]
            kana_values = row[2:]

            row_strokes.append(row_stroke)
            row_meanings.append(row_meaning)
            matrix.append(kana_values)

    return RomajiMatrix(
        col_strokes=col_strokes,
        col_meanings=col_meanings,
        row_strokes=row_strokes,
        row_meanings=row_meanings,
        matrix=matrix
    )

if __name__ == '__main__':
    # コマンドライン引数の確認
    if len(sys.argv) < 2:
        print("Usage: python romaji_matrix.py <filepath> [sheet_name]", file=sys.stderr)
        sys.exit(1)
    
    filepath = sys.argv[1]
    sheet_name = sys.argv[2] if len(sys.argv) > 2 else 'Sheet1'
    
    # Example usage
    romaji_matrix = read_from_excel(filepath, sheet_name)
    # print(romaji_matrix)
    # print()

    # roman_kana_dict = romaji_matrix.to_roman_kana_dict()
    # for roman, kana in roman_kana_dict.items():
    #     print(f"{roman}: {kana}")

    print(romaji_matrix.to_googleime())
