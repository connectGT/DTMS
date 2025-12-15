import sqlite3
import datetime
import google.generativeai as genai
from flask import Blueprint, request, jsonify, session
from notification_service import send_notification
import os
from dotenv import load_dotenv

load_dotenv()            # Load variables from .env

# Define Blueprint
chat_bp = Blueprint('chat_bp', __name__)

# --- CONFIGURATION ---
GOOGLE_API_KEY = "AIzaSyB0raqCBOfY_DPOwG6GF1Cy2DGJl49NQu0"
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('models/gemini-pro-latest')

# State Memory for the Loop
user_state = {} 

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# --- LOGIC 1: Find Free Slot ---
def find_free_slot(faculty_id, batch, start_day_index):
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    times = ['09:00', '10:00', '11:00', '12:00', '14:00', '15:00', '16:00']
    conn = get_db_connection()
    for i in range(4):
        day_idx = (start_day_index + i) % 5
        day = days[day_idx]
        for time in times:
            f_busy = conn.execute('SELECT 1 FROM schedule WHERE faculty_id = ? AND day = ? AND time = ?', (faculty_id, day, time)).fetchone()
            b_busy = conn.execute('SELECT 1 FROM schedule WHERE batch = ? AND day = ? AND time = ?', (batch, day, time)).fetchone()
            if not f_busy and not b_busy:
                conn.close()
                return day, time
    conn.close()
    return None, None

# --- LOGIC 2: Check Swap OR Substitute (Updated) ---
def check_swap_possibility(faculty_id, target_class, preferred_colleague_name=None):
    conn = get_db_connection()
    batch = target_class['batch']
    my_time = target_class['time']
    my_day = target_class['day']
    
    # 1. Find candidates teaching this SAME batch
    candidates = conn.execute('SELECT * FROM schedule WHERE batch = ? AND faculty_id != ?', (batch, faculty_id)).fetchall()
    
    best_option = None # Will store Substitution if Swap not found

    for cand in candidates:
        cand_name_row = conn.execute('SELECT name FROM faculty WHERE id = ?', (cand['faculty_id'],)).fetchone()
        cand_name = cand_name_row['name']
        
        # Filter by name if user asked
        if preferred_colleague_name and preferred_colleague_name.lower() not in cand_name.lower():
            continue 

        # CHECK 1: Is Colleague free NOW (at my time)?
        colleague_free_now = not conn.execute('SELECT 1 FROM schedule WHERE faculty_id = ? AND day = ? AND time = ?', (cand['faculty_id'], my_day, my_time)).fetchone()
        
        if colleague_free_now:
            # CHECK 2: Am I free LATER (at their time)?
            me_free_later = not conn.execute('SELECT 1 FROM schedule WHERE faculty_id = ? AND day = ? AND time = ?', (faculty_id, cand['day'], cand['time'])).fetchone()
            
            if me_free_later:
                # BEST CASE: MUTUAL SWAP
                conn.close()
                return {'type': 'swap', 'name': cand_name, 'day': cand['day'], 'time': cand['time'], 'slot_id': cand['id']}
            else:
                # FALLBACK CASE: SUBSTITUTION (They take mine, I do nothing)
                # We save this but keep looking for a Mutual Swap
                best_option = {'type': 'substitute', 'name': cand_name, 'day': my_day, 'time': my_time}

    conn.close()
    return best_option # Returns Swap if found, otherwise Substitute, otherwise None

@chat_bp.route('/chat', methods=['POST'])
def chat():
    if 'faculty_id' not in session: return jsonify({'response': "Please log in."})
    
    user_message = request.json.get('message', '').lower()
    faculty_id = session['faculty_id']
    faculty_name = session.get('username', 'Faculty') 
    state = user_state.get(faculty_id, {})

    trigger_words = ["reschedule", "change", "move", "shift", "postpone", "exchange", "swap"]
    positive_words = ["yes", "ok", "okay", "sure", "fine", "good", "do it", "confirm"]
    abort_words = ["cancel", "stop", "no thanks", "abort"]

    if any(w in user_message for w in abort_words):
        user_state[faculty_id] = {}
        return jsonify({'response': "❌ Cancelled."})

    # =========================================================================
    # PRIORITY 1: NEW REQUESTS
    # =========================================================================
    if any(w in user_message for w in trigger_words):
        conn = get_db_connection()
        all_classes = conn.execute('SELECT * FROM schedule WHERE faculty_id = ?', (faculty_id,)).fetchall()
        
        target = None
        best_score = 0
        for row in all_classes:
            current_score = 0
            clean_subject = row['subject'].lower().replace('(', '').replace(')', '')
            for word in clean_subject.split():
                if len(word) > 1 and word in user_message: current_score += 1
            if row['day'].lower() in user_message: current_score += 3
            if current_score > best_score:
                best_score = current_score
                target = row
        
        if not target and all_classes: target = all_classes[0]
        conn.close()
        
        if target:
            is_swap_intent = "swap" in user_message or "exchange" in user_message
            
            if is_swap_intent:
                # Identify Preferred Colleague
                preferred_colleague = None
                conn = get_db_connection()
                all_faculty = conn.execute('SELECT name FROM faculty WHERE id != ?', (faculty_id,)).fetchall()
                conn.close()
                for fac in all_faculty:
                    if fac['name'].split()[1].lower() in user_message: 
                        preferred_colleague = fac['name'].split()[1].lower()
                        break

                option = check_swap_possibility(faculty_id, target, preferred_colleague)
                
                if option:
                    state['target_id'] = target['id']
                    state['pending_action'] = option
                    user_state[faculty_id] = state
                    
                    if option['type'] == 'swap':
                        return jsonify({'response': f"🤝 Mutual Match! {option['name']} is free now, AND you are free during their class ({option['day']} {option['time']}). Shall we do a **Mutual Exchange**?"})
                    else:
                        # Substitution Case
                        return jsonify({'response': f"👍 Good news. {option['name']} is free right now and can cover your class. You are busy during their other slot, so this will be a **One-Way Substitution** (they cover you). Confirm?"})
                else:
                    return jsonify({'response': f"I couldn't find a valid swap with {preferred_colleague if preferred_colleague else 'anyone'}. They might be busy."})
            else:
                day, time = find_free_slot(faculty_id, target['batch'], 1)
                if day:
                    user_state[faculty_id] = {
                        'target_id': target['id'], 
                        'search_day_idx': 1, 
                        'pending_action': {'type': 'move', 'day': day, 'time': time}
                    }
                    return jsonify({'response': f"I found '{target['subject']}'. First available slot is {day} at {time}. OK?"})
                else:
                     return jsonify({'response': f"Schedule packed for '{target['subject']}'. Ask for a 'Swap'?"})
        else:
            return jsonify({'response': "You don't have any classes to reschedule."})

    # =========================================================================
    # PRIORITY 2: CONFIRMATION
    # =========================================================================
    if any(w in user_message for w in positive_words) and state.get('pending_action'):
        action = state['pending_action']
        target_id = state.get('target_id')
        conn = get_db_connection()
        old_class = conn.execute('SELECT * FROM schedule WHERE id = ?', (target_id,)).fetchone()
        
        msg = ""
        # 1. MOVE (Reschedule)
        if action['type'] == 'move':
            conn.execute('UPDATE schedule SET day = ?, time = ?, room = "Rescheduled" WHERE id = ?', (action['day'], action['time'], target_id))
            
            conn_fac = get_db_connection()
            fac_row = conn_fac.execute('SELECT name FROM faculty WHERE id = ?', (faculty_id,)).fetchone()
            real_name = fac_row['name'] if fac_row else "Faculty"
            conn_fac.close()
            send_notification(real_name, old_class['subject'], old_class['batch'], old_class['day'], old_class['time'], action['day'], action['time'])
            msg = f"✅ Done! Moved to {action['day']} at {action['time']}."

        # 2. MUTUAL SWAP (A takes B, B takes A)
        elif action['type'] == 'swap':
            my_old = conn.execute('SELECT * FROM schedule WHERE id = ?', (target_id,)).fetchone()
            conn.execute('UPDATE schedule SET day = ?, time = ? WHERE id = ?', (my_old['day'], my_old['time'], action['slot_id']))
            conn.execute('UPDATE schedule SET day = ?, time = ? WHERE id = ?', (action['day'], action['time'], target_id))
            msg = f"✅ Mutual Swap Confirmed with {action['name']}! Both schedules updated."

        # 3. SUBSTITUTION (A takes B only)
        elif action['type'] == 'substitute':
            # We just mark your class as "Taken by [Colleague]"
            # In a real app, we'd change the faculty_id, but for demo visuals, changing Room/Subject is clearer
            conn.execute('UPDATE schedule SET room = ? WHERE id = ?', (f"Taken by {action['name']}", target_id))
            msg = f"✅ Substitution Confirmed! {action['name']} will take your class. Your schedule is updated."

        conn.commit()
        conn.close()
        user_state[faculty_id] = {} 
        return jsonify({'response': msg})

    # =========================================================================
    # PRIORITY 3: REJECTION LOOP
    # =========================================================================
    if ("no" in user_message or "other" in user_message) and state.get('target_id'):
        current_idx = state.get('search_day_idx', 0) + 1
        if current_idx > 5:
            # AUTO-SUGGEST SWAP IF SLOTS RUN OUT
            conn = get_db_connection()
            target = conn.execute('SELECT * FROM schedule WHERE id = ?', (state['target_id'],)).fetchone()
            
            # Check for Swap/Sub possibilities automatically
            option = check_swap_possibility(faculty_id, target)
            conn.close()
            
            if option:
                state['pending_action'] = option
                user_state[faculty_id] = state
                if option['type'] == 'swap':
                    return jsonify({'response': f"❌ No empty slots. But {option['name']} can **Mutual Swap** on {option['day']} {option['time']}. Do this?"})
                else:
                    return jsonify({'response': f"❌ No empty slots. But {option['name']} is free now and can **Substitute** for you. Do this?"})
            else:
                return jsonify({'response': "❌ Checked all days. No slots and no coverage available."})

        conn = get_db_connection()
        target = conn.execute('SELECT * FROM schedule WHERE id = ?', (state['target_id'],)).fetchone()
        conn.close()
        
        day, time = find_free_slot(faculty_id, target['batch'], current_idx)
        if day:
            state['pending_action'] = {'type': 'move', 'day': day, 'time': time}
            state['search_day_idx'] = current_idx
            user_state[faculty_id] = state
            return jsonify({'response': f"Okay, checking next... Found a slot on {day} at {time}. Work for you?"})
        else:
            return jsonify({'response': "That day was full. Say 'Next' to keep looking."})

    # =========================================================================
    # PRIORITY 4: GENERIC AI
    # =========================================================================
    prompt = f"User said: {user_message}. You are a faculty assistant for {faculty_name}. Be helpful and short."
    try:
        response = model.generate_content(prompt).text
    except:
        response = "I'm listening."
    return jsonify({'response': response})