from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import MAIN_DISPATCHER, CONFIG_DISPATCHER, set_ev_cls
from ryu.ofproto import ofproto_v1_3, inet
from ryu.lib.packet import packet, ethernet, ipv4, udp, arp, ether_types


class TemplateRyuApp(app_manager.RyuApp):
    """
    A minimal Ryu app that logs packet-in events and installs a table-miss flow.
    """
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]  # Use OpenFlow 1.3

    def __init__(self, *args, **kwargs):
        """
        Initialize the Ryu app and any necessary variables.
        """
        # As "TemplateRyuApp" is inheriting from "app_manager.RyuApp", this is effectively 'creating' the data structure inherited from "app_manager.RyuApp"
        # This will make some sense if you have done Object Oriented Programming. If not, don't worry! It's not a necessity to completely understand this :)
        super(TemplateRyuApp, self).__init__(*args, **kwargs)


    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        """
        Method called when Switch first connects to the Ryu Controller. Used to add initial flow tables.
        """
        msg = ev.msg
        datapath = msg.datapath
        switch_id = datapath.id

        parser = datapath.ofproto_parser
        ofproto = datapath.ofproto


        self.logger.info(f"Switch Connected, DPID: {switch_id}, Loading Flows...")


    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        """
        Handles packets sent to the SDN Controller via OUTPUT: CONTROLLER.
        """
        msg = ev.msg
        datapath = msg.datapath
        switch_id = datapath.id

        parser = datapath.ofproto_parser
        ofproto = datapath.ofproto

        self.logger.info(f"PacketIn Event triggered by DPID: {switch_id}...")



        # Add appropriate tutorial methods here


    def install_flow(self, datapath, priority, match, actions=[], table_id=0, goto_table=None, idle_timeout=0, hard_timeout=0):
        """
        Use to install a flow on a switch.

        datapath: The datapath of the switch
        priority: Higher priority will appear higher on flow table, and more likely to be matched.
        match: The OFPMatch object that will be used.
        actions: A list of match options
        table_id: The table id that will be used, only necessary if you have multiple tables.
        goto_table: If you want to continue processing after finishing your actions, you can go to another table. This will specify the table id.
        idle_timeout: (seconds) how long until the network device deletes the flow
        hard_timeout: (seconds) how long period until the flow is deleted, regardless of how long it is being used.
        """
        parser = datapath.ofproto_parser
        ofproto = datapath.ofproto

        # Create a list of instructions
        instructions = []

        # If actions are found (i.e., the actions list is not blank), wrap them as instructions
        # This creates a list of instructions that effectively says to 'apply' the action
        if actions:
            instructions.append(parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS, actions))

        # If the goto_table variable set, apply the Goto Table
        if goto_table is not None:
            instructions.append(parser.OFPInstructionGotoTable(goto_table))

        # Create the flow mod message
        mod = parser.OFPFlowMod(
            datapath=datapath,
            priority=priority,
            match=match,
            instructions=instructions,
            table_id=table_id,
            idle_timeout=idle_timeout,
            hard_timeout=hard_timeout
        )

        # Send the flow mod message to the switch
        datapath.send_msg(mod)


    def send_packet_out(self, ev, actions):
        """
        Sends a Packet OUT. Used with packet_in_handler to send a packet out after received with OUTPUT: CONTROLLER.

        Example Usage:
        -> SDN Controller Receives a Packet
        -> Checks Packet Details
        -> Chooses a port to send out of based on the Packet Details (i.e., if IP == 1.1.1.1, send out Port 1)

        Ensure to send with ev and actions from packet_in_handler.
        """
        datapath = ev.msg.datapath
        parser = datapath.ofproto_parser

        out = parser.OFPPacketOut(
            datapath=datapath,
            buffer_id=ev.msg.buffer_id,
            in_port=ev.msg.match['in_port'],
            actions=actions,
            data=ev.msg.data
        )

        datapath.send_msg(out)


    @set_ev_cls(ofp_event.EventOFPErrorMsg, MAIN_DISPATCHER)
    def error_msg_handler(self, ev):
        """
        Handles OpenFlow error messages from switches.
        """
        msg = ev.msg
        switch_id = ev.msg.datapath.id
        ofproto = ev.msg.datapath.ofproto
        
        if hasattr(ofproto, 'ofp_error_type_to_str'):
            type_str = ofproto.ofp_error_type_to_str(msg.type).split('(')[0]
        else:
            type_str = f"Type({msg.type})"
        
        if hasattr(ofproto, 'ofp_error_code_to_str'):
            code_str = ofproto.ofp_error_code_to_str(msg.type, msg.code).split('(')[0]
        else:
            code_str = f"Code({msg.code})"
        
        header_line = f"--- OpenFlow Error from Switch with DPID {switch_id} ---"
        
        self.logger.error(f"\n{header_line}")
        self.logger.error(f"Type: {type_str}")
        self.logger.error(f"Code: {code_str}")
        self.logger.error(f"Error code reference:")
        self.logger.error(f"  https://github.com/osrg/ryu/blob/master/ryu/ofproto/ofproto_v1_3.py")
        self.logger.error(f"  (Search for OFPET_ and {code_str})")
        self.logger.error("-" * len(header_line))
