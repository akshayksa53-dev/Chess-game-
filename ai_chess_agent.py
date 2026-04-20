import chess
import chess.svg
import streamlit as st
import requests
import re
import random

st.set_page_config(page_title='Chess vs AI', layout='wide')

# Custom CSS for board squares - black and white
st.markdown('''
<style>
    div[data-testid="stButton"] button {
        height: 45px;
        font-size: 28px;
        padding: 0;
    }
    button:has(♜), button:has(♞), button:has(♝), button:has(♛), button:has(♚), button:has(♝), button:has(♞), button:has(♜),
    button:has(♟), button:has(♙), button:has(♖), button:has(♘), button:has(♗), button:has(♕), button:has(♔) {
        background-color: #333 !important;
    }
    button:has-text(" ") {
        background-color: #eee !important;
    }
    button:has-text(" ") {
        background-color: #222 !important;
    }
</style>
''', unsafe_allow_html=True)

if 'board' not in st.session_state:
    st.session_state.board = chess.Board()
if 'selected_square' not in st.session_state:
    st.session_state.selected_square = None
if 'move_list' not in st.session_state:
    st.session_state.move_list = []
if 'ai_moved' not in st.session_state:
    st.session_state.ai_moved = False

st.sidebar.title('Chess vs AI')
human_color = st.sidebar.radio('You play:', ['White', 'Black'], horizontal=True)
st.session_state.human_color = chess.WHITE if human_color == 'White' else chess.BLACK

if st.sidebar.button('New Game'):
    st.session_state.board.reset()
    st.session_state.selected_square = None
    st.session_state.move_list = []
    st.session_state.ai_moved = False
    st.rerun()

def get_ai_move(board, color):
    legal_moves = [str(m) for m in board.legal_moves]
    if not legal_moves:
        return None
    moves_str = ', '.join(legal_moves[:8])
    color_name = 'White' if color == chess.WHITE else 'Black'
    prompt = f'{color_name} to move. Legal: {moves_str}. Give ONE move like e2e4.'
    try:
        response = requests.post('http://localhost:11434/api/generate', json={'model': 'phi3:mini', 'prompt': prompt, 'stream': False, 'options': {'temperature': 0.3}}, timeout=15)
        result = response.json().get('response', '').strip()
        move_match = re.search(r'([a-h][1-8][a-h][1-8])', result, re.IGNORECASE)
        if move_match:
            move = move_match.group(1).lower()
            if move in legal_moves:
                return move
    except:
        pass
    return random.choice(legal_moves)

def make_move(board, move_uci):
    try:
        move_uci = move_uci.strip().lower().replace('-', '').replace(' ', '')
        if len(move_uci) > 4:
            move_uci = move_uci[:4]
        move = chess.Move.from_uci(move_uci)
        if move in board.legal_moves:
            from_sq = move.from_square
            to_sq = move.to_square
            piece = board.piece_at(from_sq)
            if piece and piece.piece_type == chess.PAWN:
                to_rank = chess.square_rank(to_sq)
                if (piece.color == chess.WHITE and to_rank == 7) or (piece.color == chess.BLACK and to_rank == 0):
                    move.promotion = chess.QUEEN
            board.push(move)
            return True
    except:
        pass
    return False

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown('### Board')
    legal_moves = list(st.session_state.board.legal_moves) if not st.session_state.board.is_game_over() else []
    
    files = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
    ranks = ['8', '7', '6', '5', '4', '3', '2', '1']
    
    # Build HTML board with black/white squares
    board_html = '<div style="display:grid;grid-template-columns:repeat(8,50px);grid-template-rows:repeat(8,50px);width:400px;border:4px solid #333;">'
    
    for rank_idx, rank in enumerate(ranks):
        for file_idx, file in enumerate(files):
            square = chess.square(file_idx, 7 - rank_idx)
            piece = st.session_state.board.piece_at(square)
            is_selected = st.session_state.selected_square == square
            is_valid_dest = False
            
            if st.session_state.selected_square is not None:
                is_valid_dest = any(m.from_square == st.session_state.selected_square and m.to_square == square for m in legal_moves)
            
            is_light = (file_idx + rank_idx) % 2 == 0
            bg = '#ffffff' if is_light else '#000000'
            
            if is_selected:
                bg = '#ffff00'
            elif is_valid_dest:
                bg = '#00ff00'
            
            piece_str = ''
            if piece:
                symbol = piece.unicode_symbol()
                # Use contrasting colors - white pieces always white, black pieces always black
                # Add text shadow for visibility on both square colors
                if piece.color == chess.WHITE:
                    piece_str = f'<span style="font-size:36px;color:white;text-shadow:1px 1px 2px black;">{symbol}</span>'
                else:
                    piece_str = f'<span style="font-size:36px;color:black;text-shadow:1px 1px 1px white;">{symbol}</span>'
            
            board_html += f'<div style="background-color:{bg};width:50px;height:50px;display:flex;align-items:center;justify-content:center;border:1px solid #666;">{piece_str}</div>'
    
    board_html += '</div>'
    st.markdown(board_html, unsafe_allow_html=True)
    
    # Hidden clickable areas for interaction
    st.write("Click a square:")
    click_col1, click_col2 = st.columns([3, 1])
    with click_col1:
        click_input = st.text_input("Enter move (e.g., e2e4):", key="move_input", placeholder="e2e4")
    with click_col2:
        if st.button("Make Move"):
            if click_input and make_move(st.session_state.board, click_input):
                move_uci = click_input.lower()
                if st.session_state.board.turn == chess.WHITE:
                    move_num = (len(st.session_state.move_list) // 2) + 1
                    st.session_state.move_list.append(f'{move_num}. {move_uci}')
                else:
                    if st.session_state.move_list:
                        st.session_state.move_list[-1] += f' {move_uci}'
                    else:
                        st.session_state.move_list.append(f'1. ... {move_uci}')
                st.session_state.ai_moved = False
                st.rerun()
    
    # Also show clickable piece buttons below
    st.write("Or click your piece:")
    for rank_idx, rank in enumerate(ranks):
        cols = st.columns(8)
        for file_idx, file in enumerate(files):
            square = chess.square(file_idx, 7 - rank_idx)
            piece = st.session_state.board.piece_at(square)
            is_selected = st.session_state.selected_square == square
            is_valid_dest = False
            
            if st.session_state.selected_square is not None:
                is_valid_dest = any(m.from_square == st.session_state.selected_square and m.to_square == square for m in legal_moves)
            
            is_light = (file_idx + rank_idx) % 2 == 0
            bg = 'white' if is_light else 'black'
            
            if is_selected:
                bg = 'yellow'
            elif is_valid_dest:
                bg = 'green'
            
            label = ''
            if piece:
                label = piece.unicode_symbol()
            
            btn_label = label if label else ' '
            if cols[file_idx].button(btn_label, key=f'sq_{file}{rank}', help=f'{file}{rank}'):
                    if st.session_state.selected_square is None:
                        piece_at = st.session_state.board.piece_at(square)
                        if piece_at and piece_at.color == st.session_state.human_color:
                            st.session_state.selected_square = square
                    else:
                        valid = any(m.from_square == st.session_state.selected_square and m.to_square == square for m in legal_moves)
                        if valid:
                            move = chess.Move(st.session_state.selected_square, square)
                            from_sq = move.from_square
                            to_sq = move.to_square
                            piece = st.session_state.board.piece_at(from_sq)
                            if piece and piece.piece_type == chess.PAWN:
                                to_rank = chess.square_rank(to_sq)
                                if (piece.color == chess.WHITE and to_rank == 7) or (piece.color == chess.BLACK and to_rank == 0):
                                    move.promotion = chess.QUEEN
                            st.session_state.board.push(move)
                            move_uci = move.uci()
                            if st.session_state.board.turn == chess.WHITE:
                                move_num = (len(st.session_state.move_list) // 2) + 1
                                st.session_state.move_list.append(f'{move_num}. {move_uci}')
                            else:
                                if st.session_state.move_list:
                                    st.session_state.move_list[-1] += f' {move_uci}'
                                else:
                                    st.session_state.move_list.append(f'1. ... {move_uci}')
                            st.session_state.selected_square = None
                            st.session_state.ai_moved = False
                        else:
                            piece_at = st.session_state.board.piece_at(square)
                            if piece_at and piece_at.color == st.session_state.human_color:
                                st.session_state.selected_square = square
                            else:
                                st.session_state.selected_square = None
                    st.rerun()
    
    if st.session_state.selected_square:
        sel_file = chr(ord('a') + chess.square_file(st.session_state.selected_square))
        sel_rank = chess.square_rank(st.session_state.selected_square) + 1
        st.write(f'Selected: {sel_file}{sel_rank}')
        if st.button('Clear Selection'):
            st.session_state.selected_square = None
            st.rerun()

    if not st.session_state.board.is_game_over() and st.session_state.board.turn != st.session_state.human_color:
        if not st.session_state.ai_moved:
            with st.spinner('AI thinking...'):
                ai_move = get_ai_move(st.session_state.board, st.session_state.board.turn)
                if ai_move and make_move(st.session_state.board, ai_move):
                    if st.session_state.board.turn == chess.WHITE:
                        move_num = (len(st.session_state.move_list) // 2) + 1
                        st.session_state.move_list.append(f'{move_num}. {ai_move}')
                    else:
                        if st.session_state.move_list:
                            st.session_state.move_list[-1] += f' {ai_move}'
                        else:
                            st.session_state.move_list.append(f'1. ... {ai_move}')
                    st.session_state.ai_moved = True
                    st.rerun()
                else:
                    if legal_moves:
                        make_move(st.session_state.board, random.choice(legal_moves))
                        st.session_state.ai_moved = True
                        st.rerun()

with col2:
    st.markdown('### Game Info')
    turn = 'White' if st.session_state.board.turn == chess.WHITE else 'Black'
    st.write(f'Turn: **{turn}**')
    if st.session_state.board.is_check():
        st.error('Check!')
    if st.session_state.board.is_game_over():
        st.success('Game Over!')
        result = st.session_state.board.result()
        if result == '1-0': st.write('Winner: White')
        elif result == '0-1': st.write('Winner: Black')
        else: st.write('Draw')
    st.markdown('### Moves')
    if st.session_state.move_list:
        st.code(' '.join(st.session_state.move_list))
    else:
        st.write('No moves yet')
    st.markdown('### How to Play')
    st.caption('1. Click your piece\n2. Click destination\n3. Move is made!')
