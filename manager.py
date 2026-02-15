"""
NHL Wildcard Standings Plugin for LEDMatrix
Displays current NHL wildcard standings with division leaders
"""

import logging
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Import from LEDMatrix base plugin system
try:
    from src.plugin_system.base_plugin import BasePlugin
except ImportError:
    # Fallback for development/testing
    class BasePlugin:
        def __init__(self, plugin_id, config, display_manager, cache_manager, plugin_manager):
            self.plugin_id = plugin_id
            self.config = config
            self.display_manager = display_manager
            self.cache_manager = cache_manager
            self.plugin_manager = plugin_manager
            self.logger = logging.getLogger(plugin_id)


class NHLWildcardStandingsPlugin(BasePlugin):
    """Plugin to display NHL wildcard standings on LED matrix"""
    
    # NHL API endpoints
    NHL_STANDINGS_API = "https://api-web.nhle.com/v1/standings/now"
    
    # Team abbreviation mappings
    TEAM_ABBREV = {
        "Anaheim Ducks": "ANA", "Boston Bruins": "BOS", "Buffalo Sabres": "BUF",
        "Calgary Flames": "CGY", "Carolina Hurricanes": "CAR", "Chicago Blackhawks": "CHI",
        "Colorado Avalanche": "COL", "Columbus Blue Jackets": "CBJ", "Dallas Stars": "DAL",
        "Detroit Red Wings": "DET", "Edmonton Oilers": "EDM", "Florida Panthers": "FLA",
        "Los Angeles Kings": "LAK", "Minnesota Wild": "MIN", "Montréal Canadiens": "MTL",
        "Montreal Canadiens": "MTL", "Nashville Predators": "NSH", "New Jersey Devils": "NJD",
        "New York Islanders": "NYI", "New York Rangers": "NYR", "Ottawa Senators": "OTT",
        "Philadelphia Flyers": "PHI", "Pittsburgh Penguins": "PIT", "San Jose Sharks": "SJS",
        "Seattle Kraken": "SEA", "St. Louis Blues": "STL", "Tampa Bay Lightning": "TBL",
        "Toronto Maple Leafs": "TOR", "Vancouver Canucks": "VAN", "Vegas Golden Knights": "VGK",
        "Washington Capitals": "WSH", "Winnipeg Jets": "WPG", "Arizona Coyotes": "ARI",
        "Utah Hockey Club": "UTA"
    }
    
    def __init__(self, plugin_id, config, display_manager, cache_manager, plugin_manager):
        """Initialize the NHL Wildcard Standings plugin"""
        super().__init__(plugin_id, config, display_manager, cache_manager, plugin_manager)
        
        self.logger.info("Initializing NHL Wildcard Standings plugin")
        
        # Cache key for standings data
        self.cache_key = f"{self.plugin_id}_standings"
        
        # Initialize standings data
        self.eastern_standings = []
        self.western_standings = []
        self.last_update = None
        
        # Load initial data
        self.update()
    
    def update(self) -> bool:
        """
        Fetch and update NHL standings data
        Returns True if successful, False otherwise
        """
        try:
            self.logger.info("Fetching NHL standings...")
            
            # Check cache first
            cached_data = self.cache_manager.get(self.cache_key)
            if cached_data and self._is_cache_valid(cached_data):
                self.logger.info("Using cached standings data")
                self._load_from_cache(cached_data)
                return True
            
            # Fetch fresh data from API
            response = requests.get(self.NHL_STANDINGS_API, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Process standings data
            self._process_standings(data)
            
            # Cache the data
            cache_data = {
                'eastern': self.eastern_standings,
                'western': self.western_standings,
                'timestamp': datetime.now().isoformat()
            }
            self.cache_manager.set(
                self.cache_key,
                cache_data,
                ttl=self.config.get('update_interval', 1800)
            )
            
            self.last_update = datetime.now()
            self.logger.info("Successfully updated NHL standings")
            return True
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to fetch NHL standings: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Error updating NHL standings: {e}", exc_info=True)
            return False
    
    def _is_cache_valid(self, cached_data: Dict) -> bool:
        """Check if cached data is still valid"""
        try:
            timestamp = datetime.fromisoformat(cached_data.get('timestamp', ''))
            age = (datetime.now() - timestamp).total_seconds()
            update_interval = self.config.get('update_interval', 1800)
            return age < update_interval
        except:
            return False
    
    def _load_from_cache(self, cached_data: Dict):
        """Load standings from cached data"""
        self.eastern_standings = cached_data.get('eastern', [])
        self.western_standings = cached_data.get('western', [])
        self.last_update = datetime.fromisoformat(cached_data.get('timestamp'))
    
    def _process_standings(self, data: Dict):
        """Process raw API standings data into organized format"""
        self.eastern_standings = []
        self.western_standings = []
        
        standings = data.get('standings', [])
        
        for team in standings:
            team_info = {
                'name': team.get('teamName', {}).get('default', ''),
                'abbrev': team.get('teamAbbrev', {}).get('default', ''),
                'conference': team.get('conferenceName', ''),
                'division': team.get('divisionName', ''),
                'wins': team.get('wins', 0),
                'losses': team.get('losses', 0),
                'otLosses': team.get('otLosses', 0),
                'points': team.get('points', 0),
                'gamesPlayed': team.get('gamesPlayed', 0),
                'divisionSequence': team.get('divisionSequence', 99),
                'conferenceSequence': team.get('conferenceSequence', 99),
                'leagueSequence': team.get('leagueSequence', 99),
                'wildcardSequence': team.get('wildcardSequence', 0),
                'goalsFor': team.get('goalFor', 0),
                'goalsAgainst': team.get('goalAgainst', 0),
                'streak': team.get('streakCount', 0)
            }
            
            # Get abbreviated name if not provided
            if not team_info['abbrev']:
                team_info['abbrev'] = self.TEAM_ABBREV.get(team_info['name'], team_info['name'][:3].upper())
            
            # Add to appropriate conference
            if 'Eastern' in team_info['conference']:
                self.eastern_standings.append(team_info)
            elif 'Western' in team_info['conference']:
                self.western_standings.append(team_info)
        
        # Sort by conference sequence (which represents the wildcard standings)
        self.eastern_standings.sort(key=lambda x: x['conferenceSequence'])
        self.western_standings.sort(key=lambda x: x['conferenceSequence'])
    
    def display(self, force_clear: bool = False) -> bool:
        """
        Render the wildcard standings on the LED matrix using scrolling 3-panel format
        Returns True if successful
        """
        try:
            if force_clear:
                self.display_manager.clear()
                return True
            
            # Check if we have data
            if not self.eastern_standings and not self.western_standings:
                self.logger.warning("No standings data available to display")
                self.update()  # Try to fetch data
                if not self.eastern_standings and not self.western_standings:
                    return False
            
            # Get display configuration
            conference = self.config.get('conference', 'Both')
            teams_to_display = self.config.get('teams_to_display', 8)
            
            # Determine which teams to display
            teams_list = []
            if conference in ['Eastern', 'Both']:
                teams_list.extend(self.eastern_standings[:teams_to_display])
            if conference in ['Western', 'Both']:
                teams_list.extend(self.western_standings[:teams_to_display])
            
            if not teams_list:
                return False
            
            # Use scrolling display - each team gets 3 panels (192 pixels)
            self._render_scrolling_standings(teams_list)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error displaying standings: {e}", exc_info=True)
            return False
    
    def _render_scrolling_standings(self, teams: List[Dict]):
        """
        Render standings in scrolling 3-panel format (192 pixels per team)
        Layout: [Logo - 64px] [Stats - 64px] [Logo - 64px]
        """
        # Panel width (64 pixels per panel)
        PANEL_WIDTH = 64
        GAME_WIDTH = PANEL_WIDTH * 3  # 192 pixels for each team matchup
        
        # Get colors
        team_color = tuple(self.config.get('team_color', [255, 255, 255]))
        stats_color = tuple(self.config.get('stats_color', [200, 200, 200]))
        wildcard_color = tuple(self.config.get('wildcard_color', [255, 165, 0]))
        header_color = tuple(self.config.get('header_color', [0, 150, 255]))
        
        # Calculate total width needed
        total_width = len(teams) * GAME_WIDTH
        
        # Get scroll speed
        scroll_speed = self.config.get('scroll_speed', 1.0)
        
        # Create scrolling content
        # For standings, we'll pair teams as matchups: 1st vs WC1, 2nd vs WC2, etc.
        for i in range(0, len(teams), 2):
            if i + 1 >= len(teams):
                # Odd number of teams, show single team centered
                self._render_team_panel(teams[i], i * GAME_WIDTH, PANEL_WIDTH)
            else:
                # Show two teams as a matchup
                team1 = teams[i]
                team2 = teams[i + 1]
                x_offset = i * GAME_WIDTH // 2
                
                self._render_matchup_panel(team1, team2, x_offset)
        
        # Enable scrolling if content is wider than display
        display_width = self.display_manager.width
        if total_width > display_width:
            self.display_manager.scroll_horizontal(
                speed=scroll_speed,
                total_width=total_width
            )
    
    def _render_matchup_panel(self, team1: Dict, team2: Dict, x_offset: int):
        """
        Render a matchup between two teams in 3-panel format
        [Team1 Logo - 64px] [Stats - 64px] [Team2 Logo - 64px]
        """
        PANEL_WIDTH = 64
        
        # Get colors
        team_color = tuple(self.config.get('team_color', [255, 255, 255]))
        stats_color = tuple(self.config.get('stats_color', [200, 200, 200]))
        wildcard_color = tuple(self.config.get('wildcard_color', [255, 165, 0]))
        
        # Determine colors based on wildcard status
        team1_color = wildcard_color if team1.get('wildcardSequence', 0) > 0 else team_color
        team2_color = wildcard_color if team2.get('wildcardSequence', 0) > 0 else team_color
        
        # Left panel - Team 1 logo/info
        self._render_team_info(
            team1,
            x_offset,
            team1_color,
            align='left'
        )
        
        # Middle panel - Stats comparison
        self._render_stats_comparison(
            team1,
            team2,
            x_offset + PANEL_WIDTH,
            stats_color
        )
        
        # Right panel - Team 2 logo/info
        self._render_team_info(
            team2,
            x_offset + (PANEL_WIDTH * 2),
            team2_color,
            align='right'
        )
    
    def _render_team_info(self, team: Dict, x: int, color: tuple, align: str = 'left'):
        """Render team logo and basic info in a 64px panel"""
        # Team abbreviation at top
        abbrev_x = x + 2 if align == 'left' else x + 40
        self.display_manager.draw_text(
            team['abbrev'],
            x=abbrev_x,
            y=8,
            color=color,
            font_path="assets/fonts/6x10.bdf"
        )
        
        # Conference rank
        rank_text = f"#{team['conferenceSequence']}"
        rank_x = x + 2 if align == 'left' else x + 40
        self.display_manager.draw_text(
            rank_text,
            x=rank_x,
            y=18,
            color=color,
            font_path="assets/fonts/5x8.bdf"
        )
        
        # Record (W-L-OT)
        record = f"{team['wins']}-{team['losses']}-{team['otLosses']}"
        record_x = x + 2 if align == 'left' else x + 20
        self.display_manager.draw_text(
            record,
            x=record_x,
            y=27,
            color=color,
            font_path="assets/fonts/4x6.bdf"
        )
    
    def _render_stats_comparison(self, team1: Dict, team2: Dict, x: int, color: tuple):
        """Render stats comparison in middle 64px panel"""
        # Points comparison
        self.display_manager.draw_text(
            "PTS",
            x=x + 22,
            y=6,
            color=color,
            font_path="assets/fonts/4x6.bdf"
        )
        
        pts_text = f"{team1['points']:3d} - {team2['points']:3d}"
        self.display_manager.draw_text(
            pts_text,
            x=x + 8,
            y=14,
            color=color,
            font_path="assets/fonts/5x8.bdf"
        )
        
        # Division info
        div1 = team1['division'][:3].upper()
        div2 = team2['division'][:3].upper()
        div_text = f"{div1} vs {div2}"
        self.display_manager.draw_text(
            div_text,
            x=x + 4,
            y=24,
            color=color,
            font_path="assets/fonts/4x6.bdf"
        )
    
    def _render_team_panel(self, team: Dict, x_offset: int, width: int):
        """Render single team panel when there's an odd number of teams"""
        team_color = tuple(self.config.get('team_color', [255, 255, 255]))
        wildcard_color = tuple(self.config.get('wildcard_color', [255, 165, 0]))
        
        color = wildcard_color if team.get('wildcardSequence', 0) > 0 else team_color
        
        # Centered team info
        self.display_manager.draw_text(
            team['abbrev'],
            x=x_offset + 20,
            y=8,
            color=color,
            font_path="assets/fonts/6x10.bdf"
        )
        
        rank_text = f"Rank: #{team['conferenceSequence']}"
        self.display_manager.draw_text(
            rank_text,
            x=x_offset + 8,
            y=18,
            color=color,
            font_path="assets/fonts/5x8.bdf"
        )
        
        record = f"{team['wins']}-{team['losses']}-{team['otLosses']}"
        self.display_manager.draw_text(
            record,
            x=x_offset + 15,
            y=27,
            color=color,
            font_path="assets/fonts/4x6.bdf"
        )
    
    def get_status(self) -> Dict:
        """Get current plugin status"""
        return {
            'last_update': self.last_update.isoformat() if self.last_update else None,
            'eastern_teams': len(self.eastern_standings),
            'western_teams': len(self.western_standings),
            'update_interval': self.config.get('update_interval', 1800)
        }


# Plugin entry point
def create_plugin(plugin_id, config, display_manager, cache_manager, plugin_manager):
    """Factory function to create plugin instance"""
    return NHLWildcardStandingsPlugin(
        plugin_id,
        config,
        display_manager,
        cache_manager,
        plugin_manager
    )
