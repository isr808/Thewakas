"""
Play-Protect Demo

Interactive demonstration of the Play-Protect companion system.
"""

from play_protect.agents.graph import create_play_protect_graph, PlayProtectState
from play_protect.companion.translator import MedicalTranslator


def print_header():
    """Print demo header."""
    print("\n" + "=" * 60)
    print("🐉 PLAY-PROTECT DEMO - Pediatric Chronic-Care Companion")
    print("=" * 60)
    print("\nThis demo simulates interactions with Ember the Dragon,")
    print("a companion for a 7-year-old child managing Type 1 Diabetes.")
    print("\nType 'quit' to exit, 'glucose <value>' to change glucose,")
    print("or any message to chat with Ember!\n")


def print_status(glucose: float, trend: str):
    """Print current status."""
    translator = MedicalTranslator()
    status_text = translator.translate_glucose_reading(glucose, trend, child_age=7)
    
    print(f"\n📊 Current Status: {status_text}")
    print(f"   Glucose: {glucose} mg/dL | Trend: {trend}")
    print("-" * 40)


def print_response(result: dict):
    """Print companion response and alerts."""
    print(f"\n🐉 Ember ({result['mood']}): {result['response']}")
    
    if result.get('parent_alert'):
        print("\n📱 Parent Notification:")
        print("-" * 30)
        print(result['parent_alert'])
        print("-" * 30)
    
    if result.get('hcp_report'):
        print("\n🏥 Healthcare Provider Report:")
        print("-" * 30)
        print(result['hcp_report'])
        print("-" * 30)
    
    # Debug info
    print(f"\n[Debug: risk={result['risk_level']:.2f}, route={result['route']}]")


def run_demo():
    """Run the interactive demo."""
    print_header()
    
    graph = create_play_protect_graph()
    
    # Initial state
    glucose = 120.0
    trend = "stable"
    child_name = "Emma"
    
    print_status(glucose, trend)
    
    while True:
        try:
            user_input = input("\n👧 Emma: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nGoodbye! Stay brave, hero! 🐉")
            break
        
        if not user_input:
            continue
        
        if user_input.lower() == 'quit':
            print("\n🐉 Ember: See you later, hero! Remember, you're amazing!")
            break
        
        # Handle glucose change command
        if user_input.lower().startswith('glucose '):
            try:
                new_glucose = float(user_input.split()[1])
                glucose = new_glucose
                
                # Determine trend based on change
                if new_glucose < 70:
                    trend = "falling"
                elif new_glucose > 200:
                    trend = "rising"
                else:
                    trend = "stable"
                
                print_status(glucose, trend)
                continue
            except (ValueError, IndexError):
                print("Usage: glucose <value> (e.g., 'glucose 75')")
                continue
        
        # Handle trend change
        if user_input.lower().startswith('trend '):
            try:
                new_trend = user_input.split()[1].lower()
                if new_trend in ['stable', 'rising', 'falling', 'rising_fast', 'falling_fast']:
                    trend = new_trend
                    print_status(glucose, trend)
                else:
                    print("Valid trends: stable, rising, falling, rising_fast, falling_fast")
                continue
            except IndexError:
                print("Usage: trend <direction>")
                continue
        
        # Process through the agent graph
        state = PlayProtectState(
            user_message=user_input,
            child_name=child_name,
            child_age=7,
            condition="Type 1 Diabetes",
            glucose_level=glucose,
            glucose_trend=trend,
        )
        
        result_state = graph(state)
        
        result = {
            "response": result_state.companion_response,
            "mood": result_state.companion_mood,
            "risk_level": result_state.risk_level,
            "route": result_state.route_decision,
            "parent_alert": result_state.parent_alert,
            "hcp_report": result_state.hcp_report,
        }
        
        print_response(result)


def run_scenarios():
    """Run predefined test scenarios."""
    print("\n" + "=" * 60)
    print("🧪 PLAY-PROTECT TEST SCENARIOS")
    print("=" * 60)
    
    graph = create_play_protect_graph()
    
    scenarios = [
        {
            "name": "Normal Interaction",
            "message": "Hi Ember! How are you today?",
            "glucose": 120.0,
            "trend": "stable",
        },
        {
            "name": "Low Glucose Alert",
            "message": "I feel a bit tired",
            "glucose": 68.0,
            "trend": "falling",
        },
        {
            "name": "Critical Low",
            "message": "I feel really weird and shaky",
            "glucose": 52.0,
            "trend": "falling_fast",
        },
        {
            "name": "High Glucose",
            "message": "I'm thirsty",
            "glucose": 280.0,
            "trend": "rising",
        },
        {
            "name": "Emotional Support",
            "message": "I hate having diabetes. It's not fair!",
            "glucose": 110.0,
            "trend": "stable",
        },
        {
            "name": "Quest Interest",
            "message": "What happens next in our adventure?",
            "glucose": 130.0,
            "trend": "stable",
        },
    ]
    
    for scenario in scenarios:
        print(f"\n{'=' * 50}")
        print(f"📋 Scenario: {scenario['name']}")
        print(f"   Glucose: {scenario['glucose']} mg/dL ({scenario['trend']})")
        print(f"   Emma says: \"{scenario['message']}\"")
        print("-" * 50)
        
        state = PlayProtectState(
            user_message=scenario["message"],
            child_name="Emma",
            child_age=7,
            condition="Type 1 Diabetes",
            glucose_level=scenario["glucose"],
            glucose_trend=scenario["trend"],
        )
        
        result = graph(state)
        
        print(f"\n🐉 Ember ({result.companion_mood}): {result.companion_response}")
        print(f"\n   Risk Level: {result.risk_level:.2f}")
        print(f"   Route: {result.route_decision}")
        
        if result.parent_alert:
            print(f"\n   📱 Parent Alert: {result.parent_alert_level}")
        
        print()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--scenarios":
        run_scenarios()
    else:
        run_demo()
