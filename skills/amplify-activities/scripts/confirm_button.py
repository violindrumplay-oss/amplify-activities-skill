# Class Gallery의 풀기 화면을 [확인]을 눌러야 판정하게 한다. 처음 확인한 답을 남겨, 맞힌 뒤와 다시 열었을 때 보여 준다
# 학생 화면에서 확인한 꼴(2026-12, 활동 일곱). challenge-creator.md '[확인]을 눌러야 판정하게'
# 쓰는 법
#   C = {'v': 'tS.cellNumericValue(1,1)'}      지금 답을 나타내는 수들. **capture는 수만 저장한다**(글이면 편집기 경고, 안내와 제출 막기가 통째로 깨짐)
#   F = 'when isBlank(tS.cellContent(1,1)) "식을 쓰시오."'      다 채우지 않았거나 읽을 수 없을 때 'when 조건 "안내"'를 이어 쓴 것
#   S = 'tC.cellNumericValue(1,1) = tS.cellNumericValue(1,1)'   맞는 조건
#   풀기 화면: [표 tS, button(U, C, F, S), 메모(script=says(C, '${'+H('v')+'}', F, S, '출제자와 같다.', '출제자와 다르다.'))]
#   cc의 스크립트에 한 줄: prevent(C, F, S, '출제자와 같아야 제출할 수 있다.')
H = lambda n: f'bS.history("{n}").elementAt(1)'   # 처음 확인한 값
now = lambda C: ' and '.join(f'bS.lastValue("{n}") = {e}' for n, e in C.items())
def button(U, C, form, same):
    cap = '\n'.join(f'capture("{n}"): {e}' for n, e in C.items())
    return {'action-button': {'resetOnNavigation': False, 'id': U(), 'alias': 'bS', 'script': f'msg = {form} otherwise ""\nlabel: "확인"\ndisabled: not(msg = "")\n{cap}\ncapture("o"): when {same} 1 otherwise 0'}}
def says(C, T, show, same, yes, no, pre='', first='처음 확인한 답'):  # show: 채우는 동안의 안내(빈칸은 ""로), no: 글 또는 'when … otherwise …'
    no = no if no.startswith('when ') else f'otherwise "{no}"'
    return f'''{pre}content: {show}
when bS.pressCount = 0 "답을 정한 뒤 [확인]을 누르시오."
when not({now(C)}) "답이 바뀌었다. [확인]을 다시 누르시오."
when {same} and {H('o')} = 1 "{yes}"
when {same} "{yes}

{first}: {T}"
{no}'''
def prevent(C, form, same, no): return f'''preventSubmissionReason: {form} when bS.pressCount = 0 or not({now(C)}) "[확인]을 눌러 출제자와 같은지 확인하시오." when {same} "" otherwise "{no}"'''
